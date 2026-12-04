# ONNX IR #531 · повторний прогін

[Бенчмарк «Лезо»](README.md) · [PR #531](https://github.com/onnx/ir-py/pull/531)

Оптимізація спільних підвиразів зіставляла атрибути з `+0.0` та `−0.0` як однакові. Після оптимізації модель повертала `[1, 0]` для обох гілок. Для гілки з від’ємним нулем еталонний результат — `[0, 1]`.

26 листопада 2026 повторно прогнано **той самий тестовий файл зі злитого коміту** на двох checkout. У батьківському checkout змінено тільки файл тесту.

| Production-код | Вихід pytest | Успішні | Помилки |
|---|---:|---:|---:|
| [Батьківський коміт](https://github.com/onnx/ir-py/commit/3e3218360bfb121b673cc6a643a541f4ac4de9b7) | 1 | 12 | 2 |
| [Злитий коміт](https://github.com/onnx/ir-py/commit/588ee507f3e4eb5d186d2fd657886084996b7c57) | 0 | 14 | 0 |

На батьківському коміті падають обидві параметризації `test_signed_zero_float_attributes_are_not_csed`. Вони перевіряють скалярний атрибут і список чисел. Решта 12 тестів проходять з обома версіями коду.

## Повторити

Середовище — Linux x86-64, CPython 3.12.8, ONNX Runtime CPU Execution Provider. Запускайте в новій робочій папці. Перший запуск нижче має завершитися кодом 1 із двома проваленими перевірками, другий — кодом 0.

~~~sh
git clone https://github.com/onnx/ir-py.git onnx-ir
base=3e3218360bfb121b673cc6a643a541f4ac4de9b7
fixed=588ee507f3e4eb5d186d2fd657886084996b7c57
test=src/onnx_ir/passes/common/common_subexpression_elimination_test.py

git -C onnx-ir worktree add --detach ../onnx-base "$base"
git -C onnx-ir worktree add --detach ../onnx-fixed "$fixed"
git -C onnx-ir show "$fixed:$test" > "onnx-base/$test"

uv venv --python 3.12.8 .venv
uv pip install --python .venv/bin/python \
  onnx==1.20.1 onnxruntime==1.24.4 onnxscript==0.6.2 onnx-ir==1.1.0 \
  numpy==2.4.3 ml-dtypes==0.5.4 typing-extensions==4.15.0 \
  sympy==1.14.0 packaging==26.4 pytest==9.0.2 parameterized==0.9.0
python="$PWD/.venv/bin/python"

for side in onnx-base onnx-fixed; do
  (
    cd "$side" || exit
    PYTHONPATH="$PWD/src" "$python" -B -c \
      'from pathlib import Path; import onnx_ir; assert Path(onnx_ir.__file__).is_relative_to(Path.cwd() / "src")' || exit
    PYTHONPATH="$PWD/src" PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 "$python" \
      -B -m pytest -o addopts='' -p no:cacheprovider -q "$test"
  )
done
~~~

Повторний прогін охоплює один модуль тестів CSE на CPU й перевіряє поведінку моделі. Повний набір тестів upstream і швидкодія не вимірювалися.

## English summary

The same upstream regression file was run against the parent and merged revisions. With the parent implementation, the scalar and list signed-zero cases fail while the 12 existing controls pass. With the merged implementation, all 14 tests pass. This is a CPU correctness replay of one CSE module.
