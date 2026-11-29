
import unittest

from core.process_manager import ProcessManager
from core.pcb import ProcessState


class TestProcessManager(unittest.TestCase):

    def setUp(self):
        self.manager = ProcessManager()

    def test_create_process(self):
        process = self.manager.create_process("Chrome")

        self.assertEqual(process.pid, 1001)
        self.assertEqual(process.name, "Chrome")
        self.assertEqual(process.state, ProcessState.NEW)

    def test_unique_process_ids(self):
        first = self.manager.create_process("Chrome")
        second = self.manager.create_process("VS Code")

        self.assertNotEqual(first.pid, second.pid)
        self.assertEqual(second.pid, first.pid + 1)

    def test_get_process(self):
        process = self.manager.create_process("Chrome")

        result = self.manager.get_process(process.pid)

        self.assertIs(result, process)

    def test_get_nonexistent_process(self):
        self.assertIsNone(self.manager.get_process(9999))

    def test_admit_process(self):
        process = self.manager.create_process("Chrome")

        self.manager.admit_process(process.pid)

        self.assertEqual(process.state, ProcessState.READY)

    def test_suspend_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.admit_process(process.pid)

        self.manager.suspend_process(process.pid)

        self.assertEqual(process.state, ProcessState.SUSPENDED)

    def test_resume_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.admit_process(process.pid)
        self.manager.suspend_process(process.pid)

        self.manager.resume_process(process.pid)

        self.assertEqual(process.state, ProcessState.READY)

    def test_terminate_process(self):
        process = self.manager.create_process("Chrome")

        self.manager.terminate_process(process.pid)

        self.assertEqual(process.state, ProcessState.TERMINATED)

    def test_process_count(self):
        first = self.manager.create_process("Chrome")
        self.manager.create_process("VS Code")

        self.manager.terminate_process(first.pid)

        self.assertEqual(self.manager.get_process_count(), 1)

    def test_empty_process_name(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("")

    def test_invalid_suspend(self):
        process = self.manager.create_process("Chrome")

        with self.assertRaises(ValueError):
            self.manager.suspend_process(process.pid)

    def test_invalid_resume(self):
        process = self.manager.create_process("Chrome")

        with self.assertRaises(ValueError):
            self.manager.resume_process(process.pid)

    def test_double_termination(self):
        process = self.manager.create_process("Chrome")
        self.manager.terminate_process(process.pid)

        with self.assertRaises(ValueError):
            self.manager.terminate_process(process.pid)


if __name__ == "__main__":
    unittest.main()
