# SPDX-License-Identifier: GPL-2.0-or-later
"""Regression tests for saving the active uEnv on Linux."""

import errno
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'usr/lib/armsom-overlay'))
import overlay


class SaveTests(unittest.TestCase):
    original = (
        b'enable_uboot_overlays=1\n#overlay_start\n'
        b'#dtoverlay=/camera.dtbo,port=1\n#overlay_end\n'
    )
    enabled = original.replace(b'#dtoverlay=', b'dtoverlay=')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        boot = Path(tmp.name)
        self.directory = boot / 'uEnv'
        self.directory.mkdir()
        self.board = self.directory / 'board.txt'
        self.board.write_bytes(self.original)
        self.link = self.directory / 'uEnv.txt'
        self.link.symlink_to(self.board.name)
        (boot / 'camera.dtbo').touch()
        metadata = patch.object(overlay, 'read_metadata', return_value={})
        metadata.start()
        self.addCleanup(metadata.stop)
        self.config = overlay.Config(boot)
        self.selection = {'camera.dtbo'}

    def make_ui(self):
        # Exercise the actual Save button without opening a curses terminal.
        ui = overlay.OverlayUI.__new__(overlay.OverlayUI)
        ui.config = self.config
        ui.selected = self.selection
        ui.saved = False
        ui.status = 'Pending'
        ui.popup = Mock()
        return ui

    def test_sync_order_and_target(self):
        events = []
        fsync, replace = os.fsync, os.replace

        def file_sync(fd):
            events.append('fsync directory' if stat.S_ISDIR(os.fstat(fd).st_mode) else 'fsync file')
            fsync(fd)

        def filesystem_sync(fd):
            self.assertTrue(os.path.samestat(os.fstat(fd), self.directory.stat()))
            events.append('syncfs')

        def rename(*args, **kwargs):
            events.append('rename')
            replace(*args, **kwargs)

        with patch.object(overlay.os, 'fsync', file_sync), \
             patch.object(overlay, 'sync_filesystem', filesystem_sync), \
             patch.object(overlay.os, 'replace', rename):
            self.assertTrue(self.config.save(self.selection))

        self.assertEqual(events, ['fsync file', 'syncfs', 'rename', 'fsync directory', 'syncfs'])
        self.assertEqual(self.link.readlink(), Path(self.board.name))
        self.assertEqual(self.board.read_bytes(), self.enabled)
        self.assertEqual(self.config.selected(), self.selection)

    def test_pre_rename_sync_failure_keeps_original_and_reports_error_in_menu(self):
        ui = self.make_ui()
        error = OSError(errno.EIO, 'injected writeback error')
        with patch.object(overlay, 'sync_filesystem', side_effect=error):
            self.assertFalse(ui.save())

        ui.popup.assert_called_once_with('Cannot save', [str(error)])
        self.assertFalse(ui.saved)
        self.assertEqual(self.link.read_bytes(), self.original)
        self.assertCountEqual(self.directory.iterdir(), [self.link, self.board])

    def test_post_rename_sync_failure_leaves_menu_with_save_unconfirmed(self):
        ui = self.make_ui()
        error = OSError(errno.EIO, 'injected writeback error')
        with patch.object(overlay, 'sync_filesystem', side_effect=[None, error]):
            with self.assertRaisesRegex(overlay.SaveUnconfirmed, 'write to disk could not be confirmed'):
                ui.save()

        ui.popup.assert_not_called()
        self.assertFalse(ui.saved)
        self.assertEqual(ui.status, 'Pending')
        self.assertEqual(self.link.read_bytes(), self.enabled)
        self.assertEqual(self.config.original, self.original)

    def test_directory_fsync_failure_still_attempts_final_sync(self):
        error = OSError(errno.EIO, 'injected directory fsync error')
        with patch.object(overlay.os, 'fsync', side_effect=[None, error]), \
             patch.object(overlay, 'sync_filesystem') as sync:
            with self.assertRaises(overlay.SaveUnconfirmed) as failure:
                self.config.save(self.selection)
        self.assertIs(failure.exception.__cause__, error)
        self.assertEqual(sync.call_count, 2)
        self.assertEqual(self.link.read_bytes(), self.enabled)

    def test_noop_does_not_prepare_a_write_or_sync(self):
        with patch.object(overlay.tempfile, 'mkstemp') as temp, \
             patch.object(overlay, 'sync_filesystem') as sync:
            self.assertFalse(self.config.save(self.config.selected()))
        temp.assert_not_called()
        sync.assert_not_called()

    def test_noop_rejects_external_edit(self):
        changed = self.original + b'# external edit\n'
        self.board.write_bytes(changed)
        with self.assertRaisesRegex(overlay.ConfigError, 'changed'):
            self.config.save(self.config.selected())
        self.assertEqual(self.board.read_bytes(), changed)

    def test_link_switch_during_first_sync_preserves_both_templates(self):
        other = self.directory / 'other-board.txt'
        other.write_bytes(self.original + b'# other carrier\n')

        def switch_board(fd):
            self.link.unlink()
            self.link.symlink_to(other.name)

        with patch.object(overlay, 'sync_filesystem', side_effect=switch_board):
            with self.assertRaisesRegex(overlay.ConfigError, 'changed during save'):
                self.config.save(self.selection)

        self.assertEqual(self.board.read_bytes(), self.original)
        self.assertEqual(self.link.readlink(), Path(other.name))
        self.assertEqual(other.read_bytes(), self.original + b'# other carrier\n')
        self.assertCountEqual(self.directory.iterdir(), [self.link, self.board, other])


if __name__ == '__main__':
    unittest.main()
