import math

FUNCTIONS = {
    "sqrt": {
        "label": "√x",
        "apply": lambda x: math.sqrt(x),
        "domain": lambda x: x >= 0,
        "domain_msg": "x должен быть ≥ 0 (функция √x)",
        "vba_expr": "Sqr({arg})",
    },
    "inv": {
        "label": "1/x",
        "apply": lambda x: 1.0 / x,
        "domain": lambda x: x != 0,
        "domain_msg": "x не должен быть равен 0 (функция 1/x)",
        "vba_expr": "(1 / ({arg}))",
    },
    "exp": {
        "label": "e^x",
        "apply": lambda x: math.exp(x),
        "domain": lambda x: True,   # определено для всех R
        "domain_msg": "",
        "vba_expr": "Exp({arg})",
    },
}

def compute_chain(x, chain):
    """
    Вычисляет F1(F2(F3(x))).
    chain — список ключей функций в порядке [F3, F2, F1] (от внутреннего к внешнему).
    Возвращает (ok, value_or_message, failed_func_label).
    """
    val = float(x)
    for key in chain:
        f = FUNCTIONS[key]
        if not f["domain"](val):
            return False, f["domain_msg"] + f" (получено {val})", f["label"]
        val = f["apply"](val)
    return True, val, None