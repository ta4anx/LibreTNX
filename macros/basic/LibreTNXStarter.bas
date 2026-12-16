REM  *****  LibreTNX BASIC STARTER  *****
REM  Launches the LibreTNX extension or standalone Python macro from LibreOffice Basic.

Option Explicit

Private Sub RunLibreTNXCommand(ByVal cmd As String, ByVal pyFunc As String)
    On Error GoTo TryUserPython
    Dim job As Object
    job = CreateUnoService("io.github.ta4anx.libretnx.Dispatcher")
    If Not IsNull(job) Then
        job.trigger(cmd)
        Exit Sub
    End If

TryUserPython:
    On Error GoTo ErrHandler
    Dim mspFactory As Object
    Dim sp As Object
    Dim sc As Object
    Dim uri As String
    mspFactory = CreateUnoService("com.sun.star.script.provider.MasterScriptProviderFactory")
    sp = mspFactory.createScriptProvider("")
    uri = "vnd.sun.star.script:LibreTNX.py$" & pyFunc & "?language=Python&location=user"
    sc = sp.getScript(uri)
    sc.invoke(Array(), Array(), Array())
    Exit Sub

ErrHandler:
    MsgBox "LibreTNX extension or LibreTNX.py was not found." & Chr(10) & _
           "Please install LibreTNX.oxt via Tools > Extension Manager.", 48, "LibreTNX"
End Sub

Sub LibreTNX_Studio()
    RunLibreTNXCommand("studio", "LibreTNX_Studio")
End Sub

Sub LibreTNX_Margin_Tool()
    RunLibreTNXCommand("tolerance", "LibreTNX_Margin_Tool")
End Sub

Sub LibreTNX_Toggle_Borders()
    RunLibreTNXCommand("toggle_borders", "LibreTNX_Toggle_Borders")
End Sub

Sub LibreTNX_Clone()
    RunLibreTNXCommand("clone", "LibreTNX_Clone")
End Sub

Sub LibreTNX_QR_Barcode()
    RunLibreTNXCommand("barcode", "LibreTNX_QR_Barcode")
End Sub

Sub LibreTNX_Calc_Batch()
    RunLibreTNXCommand("batch", "LibreTNX_Calc_Batch")
End Sub
