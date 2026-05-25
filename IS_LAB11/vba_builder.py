from functions import FUNCTIONS

VBA_TEMPLATE = '''Attribute VB_Name = "CaseSystem"
Option Explicit


Public Function F_sqrt(ByVal x As Double) As Double
    If x < 0 Then Err.Raise vbObjectError + 1, , "x < 0 in Sqr"
    F_sqrt = Sqr(x)
End Function

Public Function F_inv(ByVal x As Double) As Double
    If x = 0 Then Err.Raise vbObjectError + 2, , "x = 0 in 1/x"
    F_inv = 1 / x
End Function

Public Function F_exp(ByVal x As Double) As Double
    F_exp = Exp(x)
End Function

Public Function Compute(ByVal x As Double) As Double
    Compute = {body}
End Function

Public Sub Main()
    Dim x As Double
    x = Val(InputBox("Введите x:", "Ввод", "0"))
    On Error GoTo HandleErr
    MsgBox "y = " & Compute(x), vbInformation, "Результат"
    Exit Sub
HandleErr:
    MsgBox "Значение вне области определения: " & Err.Description, vbCritical
End Sub
'''

VBA_NAME = {"sqrt": "F_sqrt", "inv": "F_inv", "exp": "F_exp"}

def build_vba(chain):
    """chain — [F3, F2, F1]."""
    body = "x"
    expr = "x"
    for key in chain:
        name = VBA_NAME[key]
        body = f"{name}({body})"
        expr = f"{FUNCTIONS[key]['label']}({expr})"
    return VBA_TEMPLATE.format(body=body, expr_text=expr)