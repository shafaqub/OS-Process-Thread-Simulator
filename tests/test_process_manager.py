
import unittest
import math

from core.process_manager import ProcessManager
from core.pcb import ProcessState


class TestProcessManager(unittest.TestCase):

    def setUp(self):
        self.manager = ProcessManager()

    # -----------------------------------------------
    # PROCESS CREATION TESTS
    # -----------------------------------------------

    def test_create_process(self):
        process = self.manager.create_process("Chrome")

        self.assertEqual(process.pid, 1001)
        self.assertEqual(process.name, "Chrome")
        self.assertEqual(process.ppid, 0)
        self.assertEqual(process.state, ProcessState.NEW)

    def test_unique_process_ids(self):
        first = self.manager.create_process("Chrome")
        second = self.manager.create_process("VS Code")

        self.assertNotEqual(first.pid, second.pid)
        self.assertEqual(second.pid, first.pid + 1)

    def test_process_name_is_trimmed(self):
        process = self.manager.create_process("  Chrome  ")
        self.assertEqual(process.name, "Chrome")

    def test_create_process_with_valid_parent(self):
        parent = self.manager.create_process("Parent")
        child = self.manager.create_process(
            "Child",
            ppid=parent.pid
        )

        self.assertEqual(child.ppid, parent.pid)

    def test_create_process_with_no_parent(self):
        process = self.manager.create_process("System Process")
        self.assertEqual(process.ppid, 0)

    def test_create_process_with_valid_custom_values(self):
        process = self.manager.create_process(
            "Chrome",
            ppid=0,
            priority=3,
            memory_size=256
        )

        self.assertEqual(process.priority, 3)
        self.assertEqual(process.memory_size, 256)

    # -----------------------------------------------
    # PROCESS NAME VALIDATION
    # -----------------------------------------------

    def test_empty_process_name(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("")

    def test_whitespace_process_name(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("   ")

    def test_non_string_process_name(self):
        with self.assertRaises(ValueError):
            self.manager.create_process(123)

    def test_process_name_exceeds_maximum_length(self):
        long_name = "A" * 151

        with self.assertRaises(ValueError):
            self.manager.create_process(long_name)

    def test_process_name_at_maximum_length(self):
        valid_name = "A" * 150
        process = self.manager.create_process(valid_name)

        self.assertEqual(len(process.name), 150)

    # -----------------------------------------------
    # PARENT PID VALIDATION
    # -----------------------------------------------

    def test_negative_parent_pid(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", ppid=-1)

    def test_non_integer_parent_pid(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", ppid=1.5)

    def test_boolean_parent_pid(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", ppid=True)

    def test_nonexistent_parent_pid(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", ppid=9999)

    def test_terminated_parent_pid(self):
        parent = self.manager.create_process("Parent")
        self.manager.terminate_process(parent.pid)

        with self.assertRaises(ValueError):
            self.manager.create_process(
                "Child",
                ppid=parent.pid
            )

    # -----------------------------------------------
    # PRIORITY VALIDATION
    # -----------------------------------------------

    def test_zero_priority(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", priority=0)

    def test_negative_priority(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", priority=-1)

    def test_non_integer_priority(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", priority=1.5)

    def test_boolean_priority(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", priority=True)

    # -----------------------------------------------
    # MEMORY VALIDATION
    # -----------------------------------------------

    def test_zero_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", memory_size=0)

    def test_negative_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", memory_size=-100)

    def test_non_numeric_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", memory_size="large")

    def test_boolean_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("Chrome", memory_size=True)

    def test_infinite_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process(
                "Chrome",
                memory_size=math.inf
            )

    def test_nan_memory(self):
        with self.assertRaises(ValueError):
            self.manager.create_process(
                "Chrome",
                memory_size=math.nan
            )

    def test_positive_fractional_memory(self):
        process = self.manager.create_process(
            "Chrome",
            memory_size=12.5
        )

        self.assertEqual(process.memory_size, 12.5)

    # -----------------------------------------------
    # PROCESS RETRIEVAL AND LISTING
    # -----------------------------------------------

    def test_get_process(self):
        process = self.manager.create_process("Chrome")

        result = self.manager.get_process(process.pid)

        self.assertIs(result, process)

    def test_get_nonexistent_process(self):
        self.assertIsNone(self.manager.get_process(9999))

    def test_get_process_with_invalid_pid(self):
        invalid_pids = [0, -1, 1.5, "1001", None, True]

        for pid in invalid_pids:
            with self.subTest(pid=pid):
                self.assertIsNone(self.manager.get_process(pid))

    def test_get_all_processes(self):
        first = self.manager.create_process("Chrome")
        second = self.manager.create_process("Spotify")

        processes = self.manager.get_all_processes()

        self.assertEqual(len(processes), 2)
        self.assertIn(first, processes)
        self.assertIn(second, processes)

    def test_get_all_processes_returns_separate_list(self):
        self.manager.create_process("Chrome")

        processes = self.manager.get_all_processes()
        processes.clear()

        self.assertEqual(self.manager.get_total_process_count(), 1)

    # -----------------------------------------------
    # PROCESS ADMISSION
    # -----------------------------------------------

    def test_admit_process(self):
        process = self.manager.create_process("Chrome")

        self.manager.admit_process(process.pid)

        self.assertEqual(process.state, ProcessState.READY)

    def test_admit_nonexistent_process(self):
        with self.assertRaises(ValueError):
            self.manager.admit_process(9999)

    def test_admit_already_admitted_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.admit_process(process.pid)

        with self.assertRaises(ValueError):
            self.manager.admit_process(process.pid)

    # -----------------------------------------------
    # PROCESS SUSPENSION
    # -----------------------------------------------

    def test_suspend_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.admit_process(process.pid)

        self.manager.suspend_process(process.pid)

        self.assertEqual(process.state, ProcessState.SUSPENDED)

    def test_suspend_running_process(self):
        process = self.manager.create_process("Chrome")
        process.set_state(ProcessState.RUNNING)

        self.manager.suspend_process(process.pid)

        self.assertEqual(process.state, ProcessState.SUSPENDED)

    def test_suspend_waiting_process(self):
        process = self.manager.create_process("Chrome")
        process.set_state(ProcessState.WAITING)

        self.manager.suspend_process(process.pid)

        self.assertEqual(process.state, ProcessState.SUSPENDED)

    def test_suspend_new_process(self):
        process = self.manager.create_process("Chrome")

        with self.assertRaises(ValueError):
            self.manager.suspend_process(process.pid)

    def test_suspend_terminated_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.terminate_process(process.pid)

        with self.assertRaises(ValueError):
            self.manager.suspend_process(process.pid)

    def test_suspend_nonexistent_process(self):
        with self.assertRaises(ValueError):
            self.manager.suspend_process(9999)

    # -----------------------------------------------
    # PROCESS RESUMPTION
    # -----------------------------------------------

    def test_resume_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.admit_process(process.pid)
        self.manager.suspend_process(process.pid)

        self.manager.resume_process(process.pid)

        self.assertEqual(process.state, ProcessState.READY)

    def test_resume_non_suspended_process(self):
        process = self.manager.create_process("Chrome")

        with self.assertRaises(ValueError):
            self.manager.resume_process(process.pid)

    def test_resume_terminated_process(self):
        process = self.manager.create_process("Chrome")
        self.manager.terminate_process(process.pid)

        with self.assertRaises(ValueError):
            self.manager.resume_process(process.pid)

    def test_resume_nonexistent_process(self):
        with self.assertRaises(ValueError):
            self.manager.resume_process(9999)

    # -----------------------------------------------
    # PROCESS TERMINATION
    # -----------------------------------------------

    def test_terminate_process(self):
        process = self.manager.create_process("Chrome")

        self.manager.terminate_process(process.pid)

        self.assertEqual(process.state, ProcessState.TERMINATED)

    def test_terminate_nonexistent_process(self):
        with self.assertRaises(ValueError):
            self.manager.terminate_process(9999)

    def test_double_termination(self):
        process = self.manager.create_process("Chrome")
        self.manager.terminate_process(process.pid)

        with self.assertRaises(ValueError):
            self.manager.terminate_process(process.pid)

    # -----------------------------------------------
    # PROCESS COUNT TESTS
    # -----------------------------------------------

    def test_active_process_count(self):
        first = self.manager.create_process("Chrome")
        self.manager.create_process("Spotify")

        self.manager.terminate_process(first.pid)

        self.assertEqual(self.manager.get_process_count(), 1)

    def test_total_process_count(self):
        first = self.manager.create_process("Chrome")
        self.manager.create_process("Spotify")

        self.manager.terminate_process(first.pid)

        self.assertEqual(self.manager.get_total_process_count(), 2)

    def test_counts_when_no_processes_exist(self):
        self.assertEqual(self.manager.get_process_count(), 0)
        self.assertEqual(self.manager.get_total_process_count(), 0)

    # -----------------------------------------------
    # VALIDATION SAFETY TESTS
    # -----------------------------------------------

    def test_failed_creation_does_not_consume_pid(self):
        with self.assertRaises(ValueError):
            self.manager.create_process("")

        process = self.manager.create_process("Chrome")

        self.assertEqual(process.pid, 1001)


if __name__ == "__main__":
    unittest.main(verbosity=2)
