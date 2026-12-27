# Compose Previews\*.png into one contact sheet (contact_sheet.png).
# Usage: powershell -ExecutionPolicy Bypass -File contact_sheet.ps1
Add-Type -AssemblyName System.Drawing

$base = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$prev = Join-Path $base "Previews"
$out  = Join-Path $base "contact_sheet.png"

$files = Get-ChildItem $prev -Filter *.png | Sort-Object Name
if ($files.Count -eq 0) { Write-Host "no previews"; exit 1 }

$cellW = 520; $cellH = 420; $pad = 16; $txt = 34
$cols = 4
$rows = [Math]::Ceiling($files.Count / $cols)
$w = $cols * ($cellW + $pad) + $pad
$h = $rows * ($cellH + $txt + $pad) + $pad

$bmp = New-Object System.Drawing.Bitmap($w, $h)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.Clear([System.Drawing.Color]::FromArgb(24, 24, 26))
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object System.Drawing.Font("Consolas", 15, [System.Drawing.FontStyle]::Bold)
$brush = [System.Drawing.Brushes]::Gainsboro
$penBg = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(58, 58, 62), 1)

for ($i = 0; $i -lt $files.Count; $i++) {
    $c = $i % $cols; $r = [Math]::Floor($i / $cols)
    $x = $pad + $c * ($cellW + $pad)
    $y = $pad + $r * ($cellH + $txt + $pad)
    $g.DrawRectangle($penBg, $x, $y, $cellW, $cellH)
    $img = [System.Drawing.Image]::FromFile($files[$i].FullName)
    $scale = [Math]::Min($cellW / $img.Width, $cellH / $img.Height)
    $dw = $img.Width * $scale; $dh = $img.Height * $scale
    $dx = $x + ($cellW - $dw) / 2; $dy = $y + ($cellH - $dh) / 2
    $g.DrawImage($img, [int]$dx, [int]$dy, [int]$dw, [int]$dh)
    $g.DrawString($files[$i].BaseName, $font, $brush, $x + 8, $y + $cellH + 6)
    $img.Dispose()
}

$bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
$g.Dispose(); $bmp.Dispose()
Write-Host "contact sheet -> $out  ($($files.Count) tiles, ${w}x${h})"
