"""Тесты модуля vm: память, цикл интерпретации, команды этапа 3."""

import os
import unittest

import vm
from tests.helpers import assemble


def run(text: str) -> vm.Machine:
    """Собирает программу, выполняет её и возвращает машину."""
    machine = vm.Machine(assemble(text))
    machine.run()
    return machine


class CommandTests(unittest.TestCase):
    """Проверки трёх команд этапа 3."""

    def test_load_const(self):
        """load_const кладёт константу в аккумулятор."""
        self.assertEqual(run("- load_const: 447").accumulator, 447)

    def test_load_const_does_not_touch_memory(self):
        """load_const не меняет память данных."""
        self.assertEqual(run("- load_const: 5").data, [0] * vm.DATA_MEMORY_SIZE)

    def test_write_then_read(self):
        """write сохраняет аккумулятор, read возвращает его обратно."""
        machine = run(
            "- load_const: 123\n- write: 10\n- load_const: 0\n- read: 10\n"
        )
        self.assertEqual(machine.data[10], 123)
        self.assertEqual(machine.accumulator, 123)

    def test_read_of_empty_cell_is_zero(self):
        """Ячейка, в которую ничего не писали, содержит 0."""
        machine = run("- load_const: 9\n- read: 77\n")
        self.assertEqual(machine.accumulator, 0)

    def test_write_changes_only_one_cell(self):
        """write меняет только ячейку с указанным адресом."""
        machine = run("- load_const: 7\n- write: 100\n")
        changed = [i for i, value in enumerate(machine.data) if value]
        self.assertEqual(changed, [100])

    def test_extreme_values(self):
        """Наибольшая константа и последний адрес, доступный команде write."""
        machine = run("- load_const: 1048575\n- write: 2047\n")
        self.assertEqual(machine.data[2047], 1048575)

    def test_counter_and_executed(self):
        """Счётчик идёт по байтам, счётчик выполненных команд по штукам."""
        machine = run("- load_const: 1\n- write: 5\n- read: 5\n")
        self.assertEqual(machine.executed, 3)
        self.assertEqual(machine.counter, 4 + 3 + 3)

    def test_empty_program(self):
        """Пустая память команд ничего не выполняет."""
        machine = vm.Machine(b"")
        machine.run()
        self.assertEqual((machine.executed, machine.accumulator), (0, 0))

    def test_step_executes_one_command(self):
        """step выполняет ровно одну команду."""
        machine = vm.Machine(assemble("- load_const: 3\n- load_const: 4\n"))
        machine.step()
        self.assertEqual((machine.accumulator, machine.executed), (3, 1))


class MemoryModelTests(unittest.TestCase):
    """Проверки модели памяти."""

    def test_memories_are_separate(self):
        """Память команд и память данных это разные объекты."""
        machine = vm.Machine(assemble("- load_const: 1\n- write: 0\n"))
        machine.run()
        self.assertIsInstance(machine.code, bytes)
        self.assertEqual(machine.data[0], 1)
        self.assertEqual(len(machine.code), 7)

    def test_program_is_not_changed_by_run(self):
        """Выполнение не изменяет память команд."""
        code = assemble("- load_const: 1\n- write: 0\n")
        machine = vm.Machine(code)
        machine.run()
        self.assertEqual(machine.code, code)

    def test_machines_do_not_share_data(self):
        """У каждой машины своя память данных."""
        first = run("- load_const: 5\n- write: 1\n")
        second = vm.Machine(b"")
        self.assertEqual(second.data[1], 0)
        self.assertEqual(first.data[1], 5)

    def test_address_check(self):
        """Адрес должен быть внутри памяти данных."""
        machine = vm.Machine(b"")
        self.assertEqual(machine.check_address(0), 0)
        self.assertEqual(
            machine.check_address(vm.DATA_MEMORY_SIZE - 1),
            vm.DATA_MEMORY_SIZE - 1,
        )
        for address in (-1, vm.DATA_MEMORY_SIZE):
            with self.subTest(address=address):
                with self.assertRaises(vm.MachineError):
                    machine.check_address(address)

    def test_program_too_large(self):
        """Программа больше памяти команд не загружается."""
        with self.assertRaisesRegex(vm.MachineError, "память команд"):
            vm.Machine(bytes(vm.CODE_MEMORY_SIZE + 1))


class ErrorTests(unittest.TestCase):
    """Проверки ошибок выполнения."""

    def test_unknown_opcode_in_binary(self):
        """Неизвестный код операции в файле называет команду и смещение."""
        machine = vm.Machine(assemble("- read: 1\n") + bytes([99, 0, 0]))
        with self.assertRaises(vm.MachineError) as context:
            machine.run()
        self.assertIn("команда 2 (смещение 3)", str(context.exception))

    def test_truncated_binary(self):
        """Обрезанная команда в конце файла."""
        machine = vm.Machine(assemble("- read: 1\n") + bytes([0x87, 0xDF]))
        with self.assertRaisesRegex(vm.MachineError, "обрезана"):
            machine.run()

    def test_state_before_error_is_kept(self):
        """Команды до ошибки выполнены."""
        code = assemble("- load_const: 4\n- write: 8\n") + b"\x63"
        machine = vm.Machine(code)
        with self.assertRaises(vm.MachineError):
            machine.run()
        self.assertEqual(machine.data[8], 4)


class NegTests(unittest.TestCase):
    """Проверки команды neg: минус значение ячейки (аккумулятор + B)."""

    def test_spec_example(self):
        """neg 1021 при нулевом аккумуляторе берёт ячейку 1021."""
        machine = run(
            "- load_const: 55\n- write: 1021\n- load_const: 0\n- neg: 1021\n"
        )
        self.assertEqual(machine.accumulator, -55)

    def test_address_is_accumulator_plus_offset(self):
        """Адрес операнда складывается из аккумулятора и смещения."""
        machine = run(
            "- load_const: 9\n- write: 12\n"
            "- load_const: 4\n- neg: 8\n"
        )
        self.assertEqual(machine.accumulator, -9)

    def test_memory_is_not_changed_by_neg(self):
        """neg меняет только аккумулятор, ячейка остаётся прежней."""
        machine = run(
            "- load_const: 6\n- write: 3\n- load_const: 0\n- neg: 3\n"
        )
        self.assertEqual(machine.data[3], 6)
        self.assertEqual(machine.accumulator, -6)

    def test_result_is_saved_by_write(self):
        """Результат попадает в память после write."""
        machine = run(
            "- load_const: 6\n- write: 3\n- load_const: 0\n"
            "- neg: 3\n- write: 4\n"
        )
        self.assertEqual(machine.data[4], -6)

    def test_negating_zero(self):
        """Минус ноль это ноль (в том числе для пустой ячейки)."""
        self.assertEqual(run("- load_const: 0\n- neg: 100\n").accumulator, 0)

    def test_double_negation(self):
        """Два применения neg возвращают исходное число."""
        machine = run(
            "- load_const: 21\n- write: 1\n- load_const: 0\n- neg: 1\n"
            "- write: 2\n- load_const: 0\n- neg: 2\n"
        )
        self.assertEqual(machine.accumulator, 21)

    def test_largest_values(self):
        """Наибольшая константа и последняя ячейка памяти данных."""
        machine = run(
            "- load_const: 1048575\n- write: 2047\n- load_const: 0\n"
            "- neg: 2047\n"
        )
        self.assertEqual(machine.accumulator, -1048575)
        last = vm.DATA_MEMORY_SIZE - 1
        machine = vm.Machine(assemble("- load_const: 0\n- neg: 8191\n"))
        machine.data[last] = 3
        machine.run()
        self.assertEqual(machine.accumulator, -3)

    def test_negative_accumulator_can_be_used_in_address(self):
        """Отрицательный аккумулятор смещает адрес вниз."""
        machine = run(
            "- load_const: 8\n- write: 20\n- load_const: 5\n- write: 0\n"
            "- load_const: 0\n- neg: 0\n- write: 1\n"
        )
        self.assertEqual(machine.data[1], -5)

    def test_address_after_sum_is_checked(self):
        """Сумма адреса выходит за память данных: ошибка с номером команды."""
        machine = vm.Machine(assemble("- load_const: 1\n- neg: 8191\n"))
        with self.assertRaisesRegex(vm.MachineError, "адрес 8192"):
            machine.run()

    def test_negative_address_is_rejected(self):
        """Отрицательный адрес (аккумулятор меньше нуля) отвергается."""
        machine = vm.Machine(assemble(
            "- load_const: 9\n- write: 0\n- load_const: 0\n- neg: 0\n"
            "- neg: 3\n"
        ))
        with self.assertRaisesRegex(vm.MachineError, "адрес -6"):
            machine.run()

    def test_neg_demo_program(self):
        """Программа neg_demo.yaml даёт ожидаемые результаты."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "programs", "neg_demo.yaml"),
                  encoding="utf-8") as handle:
            machine = run(handle.read())
        self.assertEqual(machine.data[5:9], [100, 7, 0, 1048575])
        self.assertEqual(machine.data[15:20], [-100, -7, 0, -1048575, 100])


class CopyArrayTests(unittest.TestCase):
    """Проверки тестовой программы этапа: копирование массива."""

    PROGRAM = (
        "- load_const: 11\n- write: 10\n- load_const: 22\n- write: 11\n"
        "- load_const: 33\n- write: 12\n"
        "- read: 10\n- write: 20\n- read: 11\n- write: 21\n"
        "- read: 12\n- write: 22\n"
    )

    def test_array_is_copied(self):
        """Значения из ячеек 10-12 оказываются в ячейках 20-22."""
        machine = run(self.PROGRAM)
        self.assertEqual(machine.data[10:13], [11, 22, 33])
        self.assertEqual(machine.data[20:23], [11, 22, 33])
        self.assertEqual(machine.data[13:20], [0] * 7)

    def test_source_is_kept(self):
        """Исходный массив после копирования не меняется."""
        machine = run(self.PROGRAM)
        self.assertEqual(machine.data[10:13], [11, 22, 33])


if __name__ == "__main__":
    unittest.main()
