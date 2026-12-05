<#
Laat de Catala-modellen rekenen met eigen invoer.

Voorbeelden:
  .\bereken.ps1 belasting 45000
  .\bereken.ps1 belasting 20000 30000 60000
  .\bereken.ps1 erfenis -Rekenboedel 400000 -Kinderen 2 -Echtgenoot -Gezinswoning 250000
  .\bereken.ps1 erfenis -Rekenboedel 200000 -Kinderen 1 -VerworpenZonderOpvolgers 1

Bij belasting: -Kinderen is het aantal kinderen ten laste, -Gehandicapt en
-JongerDanDrie zeggen hoeveel daarvan gehandicapt zijn of jonger dan drie jaar
(zonder vermindering kinderopvang). Jonge kinderen worden eerst aan de kinderen
zonder handicap toegekend.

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
  [decimal]$Gezinswoning = 0,
  [int]$Gehandicapt = 0,
  [int]$JongerDanDrie = 0,
  [switch]$EnkelVerwanten,
  [decimal]$Beroepsinkomen = 0,
  [decimal]$Leeflonen = 0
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
  if ($Gehandicapt -gt $Kinderen -or $JongerDanDrie -gt $Kinderen) { throw 'Meer gehandicapte of jonge kinderen dan kinderen.' }
  $kinderlijst = @()
  for ($n = 0; $n -lt $Kinderen; $n++) {
    $metHandicap = $n -ge ($Kinderen - $Gehandicapt)
    $kinderlijst += @{ gehandicapt = [bool]$metHandicap; jonger_dan_drie_zonder_kinderopvang = ($n -lt $JongerDanDrie) }
  }
  foreach ($i in $Inkomen) {
    Write-Host "`nBelastbaar inkomen: $($i.ToString('N2')), $Kinderen kind(eren) ten laste" -ForegroundColor Cyan
    Invoke-Catala 'src/personenbelasting_2026.catala_en' 'Personenbelasting' @{
      belastbaar_inkomen        = $i
      kinderen                  = [object[]]$kinderlijst
      gezin_enkel_met_verwanten = [bool]$EnkelVerwanten
      netto_beroepsinkomsten    = $Beroepsinkomen
      leeflonen                 = $Leeflonen
    }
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
