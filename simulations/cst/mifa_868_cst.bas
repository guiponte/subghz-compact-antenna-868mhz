' =====================================================================
' MIFA 869,525 MHz - placa de teste 30 x 90 mm em FR4 1,6 mm
' Macro VBA para CST Studio Suite (testada na sintaxe do CST 2021)
'
' Constroi o modelo parametrico completo:
'   - substrato FR4 30 x 90 mm (parametros eps_r e tand)
'   - plano de massa 30 x 70 mm nas duas faces, ligado por vias na periferia
'   - MIFA em meandro de 4 linhas na zona livre de 30 x 20 mm
'   - porta discreta de 50 Ohm na alimentacao
'   - fronteiras abertas, banda 0,7 a 1,0 GHz, monitor de campo distante
'
' Tudo fica no History List, por isso pode mudar os parametros
' (tp, xf, eps_r, ...) e correr de novo, ou fazer um Parameter Sweep.
'
' Correr: Home > Macros > Edit VBA Macro (ou Run VBA Code), colar e Run.
' Ver simulations/cst/LEIA-ME.md
' =====================================================================

Option Explicit

Sub Main ()

    ' ---------------- parametros (mm) ----------------
    StoreParameter "Wb", 30          ' largura da placa
    StoreParameter "Lg", 70         ' comprimento do plano de massa
    StoreParameter "La", 20         ' comprimento da zona livre da antena
    StoreParameter "hsub", 1.6      ' espessura do FR4
    StoreParameter "tcu", 0.035     ' espessura do cobre (1 oz)
    StoreParameter "eps_r", 4.4     ' permitividade do FR4 (ajustar com a medicao)
    StoreParameter "tand", 0.02     ' tangente de perdas do FR4
    StoreParameter "wt", 1           ' largura da pista da antena
    StoreParameter "h1", 4           ' altura da 1.a linha acima da massa
    StoreParameter "sp", 4           ' passo entre linhas do meandro
    StoreParameter "xs", 1          ' posicao do curto a massa
    StoreParameter "xf", 15          ' posicao da alimentacao
    StoreParameter "xret", 2        ' x das voltas do lado esquerdo
    StoreParameter "xr", 28.5       ' x das voltas do lado direito
    StoreParameter "tp", 23          ' comprimento da ultima linha (ponta, para afinar)
    StoreParameter "gap", 1         ' folga da porta entre a massa e a alimentacao
    StoreParameter "rvia", 0.3      ' raio das vias
    StoreParameter "f0", 0.869525   ' frequencia central (GHz)

    ' ---------------- unidades ----------------
    Dim s As String
    s = "With Units" & vbLf & _
        "  .Geometry ""mm""" & vbLf & _
        "  .Frequency ""GHz""" & vbLf & _
        "  .Time ""ns""" & vbLf & _
        "End With"
    AddToHistory "define units", s

    ' ---------------- materiais ----------------
    s = "With Material" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name ""FR4_pen""" & vbLf & _
        "  .FrqType ""all""" & vbLf & _
        "  .Type ""Normal""" & vbLf & _
        "  .Epsilon ""eps_r""" & vbLf & _
        "  .Mu ""1""" & vbLf & _
        "  .TanD ""tand""" & vbLf & _
        "  .TanDFreq ""f0""" & vbLf & _
        "  .TanDGiven ""True""" & vbLf & _
        "  .TanDModel ""ConstTanD""" & vbLf & _
        "  .Colour ""0.2"", ""0.6"", ""0.3""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define material: FR4_pen", s

    s = "With Material" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name ""Cu_pen""" & vbLf & _
        "  .FrqType ""all""" & vbLf & _
        "  .Type ""Lossy metal""" & vbLf & _
        "  .Mu ""1""" & vbLf & _
        "  .Sigma ""5.8e7""" & vbLf & _
        "  .Colour ""1"", ""0.6"", ""0.2""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define material: Cu_pen", s

    ' ---------------- placa ----------------
    AddBrick "substrato", "FR4_pen", "0", "Wb", "-Lg", "La", "-hsub", "0"
    AddBrick "massa_topo", "Cu_pen", "0", "Wb", "-Lg", "0", "0", "tcu"
    AddBrick "massa_fundo", "Cu_pen", "0", "Wb", "-Lg", "0", "-hsub-tcu", "-hsub"

    ' vias na periferia do plano de massa (passo de 5 mm)
    Dim i As Integer, n As Integer
    n = 0
    For i = 0 To 13
        n = n + 1
        AddVia n, "1", CStr(-1 - 5 * i)              ' lado esquerdo
        n = n + 1
        AddVia n, "Wb-1", CStr(-1 - 5 * i)            ' lado direito
    Next i
    For i = 1 To 5
        n = n + 1
        AddVia n, CStr(5 * i), "-1"                  ' borda junto a antena (x = 5..25 mm, inteiros: evita a virgula decimal do Windows em PT)
    Next i

    ' ---------------- MIFA (pistas no topo) ----------------
    ' curto a massa e alimentacao (verticais ate a 1.a linha)
    AddBrick "curto", "Cu_pen", "xs-wt/2", "xs+wt/2", "0", "h1-wt/2", "0", "tcu"
    AddBrick "alimentacao", "Cu_pen", "xf-wt/2", "xf+wt/2", "gap", "h1-wt/2", "0", "tcu"
    ' linha 1 (y = h), de xs a xr
    AddBrick "linha1", "Cu_pen", "xs-wt/2", "xr+wt/2", "h1-wt/2", "h1+wt/2", "0", "tcu"
    AddBrick "volta1", "Cu_pen", "xr-wt/2", "xr+wt/2", "h1+wt/2", "h1+sp-wt/2", "0", "tcu"
    ' linha 2 (y = h+s), de xr a xret
    AddBrick "linha2", "Cu_pen", "xret-wt/2", "xr+wt/2", "h1+sp-wt/2", "h1+sp+wt/2", "0", "tcu"
    AddBrick "volta2", "Cu_pen", "xret-wt/2", "xret+wt/2", "h1+sp+wt/2", "h1+2*sp-wt/2", "0", "tcu"
    ' linha 3 (y = h+2s), de xret a xr
    AddBrick "linha3", "Cu_pen", "xret-wt/2", "xr+wt/2", "h1+2*sp-wt/2", "h1+2*sp+wt/2", "0", "tcu"
    AddBrick "volta3", "Cu_pen", "xr-wt/2", "xr+wt/2", "h1+2*sp+wt/2", "h1+3*sp-wt/2", "0", "tcu"
    ' linha 4 (ponta), de xr ate xr-tp  -> afinar com o parametro tp
    AddBrick "ponta", "Cu_pen", "xr-tp", "xr+wt/2", "h1+3*sp-wt/2", "h1+3*sp+wt/2", "0", "tcu"

    ' ---------------- porta discreta de 50 Ohm ----------------
    s = "With DiscretePort" & vbLf & _
        "  .Reset" & vbLf & _
        "  .PortNumber ""1""" & vbLf & _
        "  .Type ""SParameter""" & vbLf & _
        "  .Label """"" & vbLf & _
        "  .Impedance ""50""" & vbLf & _
        "  .Voltage ""1.0""" & vbLf & _
        "  .Current ""1.0""" & vbLf & _
        "  .SetP1 ""False"", ""xf"", ""0"", ""tcu""" & vbLf & _
        "  .SetP2 ""False"", ""xf"", ""gap"", ""tcu""" & vbLf & _
        "  .InvertDirection ""False""" & vbLf & _
        "  .LocalCoordinates ""False""" & vbLf & _
        "  .Monitor ""True""" & vbLf & _
        "  .Radius ""0.0""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define discrete port: 1", s

    ' ---------------- frequencia, fronteiras, monitores ----------------
    AddToHistory "define frequency range", "Solver.FrequencyRange ""0.7"", ""1.0"""

    s = "With Boundary" & vbLf & _
        "  .Xmin ""expanded open""" & vbLf & _
        "  .Xmax ""expanded open""" & vbLf & _
        "  .Ymin ""expanded open""" & vbLf & _
        "  .Ymax ""expanded open""" & vbLf & _
        "  .Zmin ""expanded open""" & vbLf & _
        "  .Zmax ""expanded open""" & vbLf & _
        "  .Xsymmetry ""none""" & vbLf & _
        "  .Ysymmetry ""none""" & vbLf & _
        "  .Zsymmetry ""none""" & vbLf & _
        "End With"
    AddToHistory "define boundaries", s

    s = "With Monitor" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name ""farfield (f=f0)""" & vbLf & _
        "  .Domain ""Frequency""" & vbLf & _
        "  .FieldType ""Farfield""" & vbLf & _
        "  .MonitorValue ""f0""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define farfield monitor: farfield (f=f0)", s

    s = "With Monitor" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name ""h-field (f=f0)""" & vbLf & _
        "  .Domain ""Frequency""" & vbLf & _
        "  .FieldType ""Hfield""" & vbLf & _
        "  .MonitorValue ""f0""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define monitor: h-field (f=f0)", s

    MsgBox "Modelo da MIFA criado. Confirme o desenho e inicie o Time Domain Solver.", vbInformation, "MIFA 868"

End Sub

' Cria um paralelepipedo no componente "placa" (coordenadas como expressoes)
Sub AddBrick (nm As String, mat As String, x1 As String, x2 As String, _
              y1 As String, y2 As String, z1 As String, z2 As String)
    Dim s As String
    s = "With Brick" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name """ & nm & """" & vbLf & _
        "  .Component ""placa""" & vbLf & _
        "  .Material """ & mat & """" & vbLf & _
        "  .Xrange """ & x1 & """, """ & x2 & """" & vbLf & _
        "  .Yrange """ & y1 & """, """ & y2 & """" & vbLf & _
        "  .Zrange """ & z1 & """, """ & z2 & """" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define brick: placa:" & nm, s
End Sub

' Cria uma via (cilindro de cobre) entre as duas faces e mete-a no substrato
Sub AddVia (k As Integer, xc As String, yc As String)
    Dim s As String, nm As String
    nm = "via_" & CStr(k)
    s = "With Cylinder" & vbLf & _
        "  .Reset" & vbLf & _
        "  .Name """ & nm & """" & vbLf & _
        "  .Component ""placa""" & vbLf & _
        "  .Material ""Cu_pen""" & vbLf & _
        "  .OuterRadius ""rvia""" & vbLf & _
        "  .InnerRadius ""0""" & vbLf & _
        "  .Axis ""z""" & vbLf & _
        "  .Zrange ""-hsub"", ""0""" & vbLf & _
        "  .Xcenter """ & xc & """" & vbLf & _
        "  .Ycenter """ & yc & """" & vbLf & _
        "  .Segments ""0""" & vbLf & _
        "  .Create" & vbLf & _
        "End With"
    AddToHistory "define cylinder: placa:" & nm, s
    AddToHistory "boolean insert shapes: placa:substrato, placa:" & nm, _
                 "Solid.Insert ""placa:substrato"", ""placa:" & nm & """"
End Sub
