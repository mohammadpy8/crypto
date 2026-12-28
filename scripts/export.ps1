$ErrorActionPreference = 'Stop'
$app = New-Object -ComObject PowerPoint.Application
$deck = $app.Presentations.Open((Resolve-Path presentation/presentation.pptx).Path, -1, 0, 0)
try {
    $deck.SaveAs((Join-Path $PWD 'presentation/presentation.pdf'),32)
    foreach ($slide in $deck.Slides) {
        foreach ($shape in $slide.Shapes) {
            if ($shape.HasTextFrame -and $shape.TextFrame.HasText) {
                if ($shape.TextFrame.TextRange.BoundHeight -gt ($shape.Height + 4)) {
                    Write-Output "Overflow on $($slide.SlideIndex) $($shape.Name)"
                }
            }
        }
    }
} finally {
    $deck.Close()
}
