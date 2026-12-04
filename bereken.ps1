<#
Laat de Catala-modellen rekenen met eigen invoer.

Voorbeelden:
  .\bereken.ps1 belasting 45000
  .\bereken.ps1 belasting 20000 30000 60000
  .\bereken.ps1 erfenis -Rekenboedel 400000 -Kinderen 2 -Echtgenoot -Gezinswoning 250000
  .\bereken.ps1 erfenis -Rekenboedel 200000 -Kinderen 1 -VerworpenZonderOpvolgers 1

Elke berekening gebeurt door de Catala-interpreter zelf, niet door dit script.
#>
param(
  [Parameter(Mandatory, Position = 0)][ValidateSet('belasting', 'erfenis')][string]$Model,
  [Parameter(Position = 1, ValueFromRemainingArguments)][decimal[]]$Inkomen,
  [decimal]$Rekenboedel = 0,
  [int]$Kinderen = 0,
  [int]$VerworpenZonderOpvolgers = 0,
  [int]$VerworpenMetOpvolgers = 0,
  [switch]$Echtgenoot,
  [decimal]$Gezinswoning = 0
)

$map = $PSScriptRoot
$inv = [Globalization.CultureInfo]::InvariantCulture

function Invoke-Catala([string]$bestand, [string]$scope, [hashtable]$invoer) {
  $json = ($invoer | ConvertTo-Json -Compress -Depth 5)
  # Windows PowerShell 5.1 geeft aanhalingstekens niet correct door aan native programma's
  $json = $json -replace '"', '\"'
  catala interpret (Join-Path $map $bestand) -s $scope --input $json
}

if ($Model -eq 'belasting') {
  if (-not $Inkomen) { throw 'Geef minstens één belastbaar inkomen op, bv. .\bereken.ps1 belasting 45000' }
  foreach ($i in $Inkomen) {
    Write-Host "`nBelastbaar inkomen: $($i.ToString('N2'))" -ForegroundColor Cyan
    Invoke-Catala 'src/personenbelasting_2026.catala_en' 'Personenbelasting' @{ belastbaar_inkomen = $i }
  }
}
else {
  $lijst = @()
  $normaal = $Kinderen - $VerworpenZonderOpvolgers - $VerworpenMetOpvolgers
  if ($normaal -lt 0) { throw 'Er zijn meer verworpen kinderen dan kinderen.' }
  1..$normaal | Where-Object { $normaal -gt 0 } | ForEach-Object { $lijst += @{ heeft_verworpen = $false; wordt_vertegenwoordigd = $false } }
  1..$VerworpenZonderOpvolgers | Where-Object { $VerworpenZonderOpvolgers -gt 0 } | ForEach-Object { $lijst += @{ heeft_verworpen = $true; wordt_vertegenwoordigd = $false } }
  1..$VerworpenMetOpvolgers | Where-Object { $VerworpenMetOpvolgers -gt 0 } | ForEach-Object { $lijst += @{ heeft_verworpen = $true; wordt_vertegenwoordigd = $true } }
  Write-Host ("`nRekenboedel {0}, {1} kind(eren), echtgenoot: {2}" -f $Rekenboedel.ToString('N2'), $Kinderen, [bool]$Echtgenoot) -ForegroundColor Cyan
  Invoke-Catala 'src/erfrecht_reserve.catala_en' 'VoorbehoudenErfdeel' @{
    kinderen                        = [object[]]$lijst
    langstlevende_echtgenoot        = [bool]$Echtgenoot
    rekenboedel                     = $Rekenboedel
    waarde_gezinswoning_en_huisraad = $Gezinswoning
  }
}
