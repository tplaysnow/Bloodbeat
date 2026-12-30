# Bake the installed Windows display faces at large size with whole-glyph coverage.
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Drawing
$ci=[Globalization.CultureInfo]::InvariantCulture
$metrics = "namespace film`n"
foreach($idx in 0,1,2) {
    $family=@('Times New Roman','Consolas','Times New Roman')[$idx]
    $style=@(1,1,3)[$idx]
    $face=[Drawing.FontFamily]::new($family)
    $tile=416
    $w=$tile*12; $h=$tile*8
    $bitmap=[Drawing.Bitmap]::new($w,$h,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g=[Drawing.Graphics]::FromImage($bitmap)
    $g.SmoothingMode='AntiAlias'
    $g.Clear([Drawing.Color]::Transparent)
    $sz=330
    $fmt=[Drawing.StringFormat]::GenericTypographic
    $fmt.FormatFlags=$fmt.FormatFlags -bor [Drawing.StringFormatFlags]::MeasureTrailingSpaces
    $font=[Drawing.Font]::new($face,$sz,$style,[Drawing.GraphicsUnit]::Pixel)
    $asc=$sz*$face.GetCellAscent($style)/$face.GetEmHeight($style)
    $widths=@()
    foreach ($i in 0..94){
        $char=([char]($i+32)).ToString()
        $path=[Drawing.Drawing2D.GraphicsPath]::new()
        $x=($i%12)*$tile+42
        $y=[math]::Floor($i/12)*$tile+310-$asc
        $path.AddString($char,$face,$style,$sz,[Drawing.PointF]::new($x,$y),$fmt)
        $g.FillPath([Drawing.Brushes]::White,$path)
        $widths+=$g.MeasureString($char,$font,[Drawing.PointF]::Empty,$fmt).Width.ToString('0.00',$ci)
        $path.Dispose()
    }
    $bitmap.Save("$PSScriptRoot\assets\type$idx.png",[Drawing.Imaging.ImageFormat]::Png)
    $metrics+="pub const ADV$($idx): [f32; 95] = ["+($widths -join ', ')+"]`n"
    $g.Dispose();$bitmap.Dispose();$font.Dispose();$face.Dispose()
}
[IO.File]::WriteAllText("$PSScriptRoot\film\metrics.blood",$metrics)
