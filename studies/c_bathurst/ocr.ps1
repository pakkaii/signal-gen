# Windows' own text reader (OCR) on data/png/<pattern>.png -> data/ocr/<name>.txt with word positions. Local only.
param([string]$pattern)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics,ContentType=WindowsRuntime]
$as = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Wait-Op($op, $t) { $k = $as.MakeGenericMethod($t).Invoke($null, @($op)); $k.Wait(-1) | Out-Null; $k.Result }
$e = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
$d = Join-Path $PSScriptRoot 'data'; New-Item -ItemType Directory -Force (Join-Path $d 'ocr') | Out-Null
foreach ($f in Get-ChildItem (Join-Path $d 'png') -Filter "$pattern.png") {
  $s = Wait-Op ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
  $r = Wait-Op ($s.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
  $b = Wait-Op ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($r)) ([Windows.Graphics.Imaging.BitmapDecoder])
  $m = Wait-Op ($b.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
  $o = Wait-Op ($e.RecognizeAsync($m)) ([Windows.Media.Ocr.OcrResult])
  $L = foreach ($l in $o.Lines) { foreach ($w in $l.Words) { "{0:0}`t{1:0}`t{2:0}`t{3:0}`t{4}" -f $w.BoundingRect.X, $w.BoundingRect.Y, $w.BoundingRect.Width, $w.BoundingRect.Height, $w.Text } }
  [IO.File]::WriteAllLines((Join-Path $d ('ocr\' + $f.BaseName + '.txt')), [string[]]$L); $r.Dispose()
}
