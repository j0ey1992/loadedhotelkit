# Opens everything a maker needs. Fetches what is missing, once, into this person's own folder. Nothing here needs administrator rights.
$ErrorActionPreference='Stop';$ProgressPreference='SilentlyContinue';[Net.ServicePointManager]::SecurityProtocol='Tls12'
$own=if($env:LOADED_HOME){$env:LOADED_HOME}else{Join-Path $env:LOCALAPPDATA 'LoadedCreator'};New-Item -ItemType Directory -Force $own|Out-Null
function Say($t){Write-Host "  $t"}
function Stop-Here($t){Write-Host '';Write-Host "  $t" -ForegroundColor Yellow;exit 1}
Write-Host '';Write-Host '  LOADED HOTEL' -ForegroundColor White;Write-Host '  Make a game, a room, a character or furniture. No coding.' -ForegroundColor Gray;Write-Host ''
try{
 # 1. Node, which runs the live window. Uses yours when it is new enough.
 $node=(Get-Command node.exe -ErrorAction SilentlyContinue).Source;$ok=$false
 if($node){$v=[version]((& $node --version).TrimStart('v') -replace '-.*$','');$ok=$v -ge [version]'22.18.0'}
 if(-not $ok){
  $dir=Join-Path $own 'node';$node=Join-Path $dir 'node.exe'
  if(-not(Test-Path $node)){
   Say 'Getting ready. This happens once and takes a minute.'
   $arch=if($env:PROCESSOR_ARCHITECTURE -eq 'ARM64' -or $env:PROCESSOR_ARCHITEW6432 -eq 'ARM64'){'arm64'}else{'x64'}
   $rel=((Invoke-WebRequest -UseBasicParsing 'https://nodejs.org/dist/index.json').Content|ConvertFrom-Json)|Where-Object{$_.lts -and $_.version -match '^v2[24]\.'}|Select-Object -First 1
   $name="node-$($rel.version)-win-$arch";$zip=Join-Path $own "$name.zip";$sums=(Invoke-WebRequest -UseBasicParsing "https://nodejs.org/dist/$($rel.version)/SHASUMS256.txt").Content
   if($sums -is [byte[]]){$sums=[Text.Encoding]::UTF8.GetString($sums)}
   $want=(($sums -split "`n")|Where-Object{$_ -match "\s$([regex]::Escape($name)).zip\s*$"}) -replace '\s.*$',''
   Invoke-WebRequest -UseBasicParsing "https://nodejs.org/dist/$($rel.version)/$name.zip" -OutFile $zip
   if(-not $want -or (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower() -ne $want.Trim()){Remove-Item $zip;Stop-Here 'The download arrived damaged. Try again.'}
   $tmp=Join-Path $own 'node-new';if(Test-Path $tmp){Remove-Item -Recurse -Force $tmp -Confirm:$false};Expand-Archive $zip $tmp;Move-Item (Join-Path $tmp $name) $dir;Remove-Item -Recurse -Force $tmp -Confirm:$false;Remove-Item $zip
  }
 }
 $env:PATH="$(Split-Path $node);$own\py\Scripts;$own\codex\node_modules\.bin;$env:USERPROFILE\.local\bin;$env:USERPROFILE\.grok\bin;$env:PATH"
 if(-not(Test-Path (Join-Path $own 'py\Scripts\python.exe'))){Say 'Getting the drawing tools.'}
 & $node start\python.mjs $own;if($LASTEXITCODE){Stop-Here 'The drawing tools did not arrive. Check your internet and start again.'}
 # 2. Whose subscription? Asked once.
 $file=Join-Path $own 'helper.txt';$who=if($env:LOADED_HELPER){$env:LOADED_HELPER}elseif(Test-Path $file){(Get-Content $file -TotalCount 1).Trim()}else{''}
 while($who -notin 'claude','codex','grok'){Say 'Which one do you have?';Write-Host '';Say '1  Claude (a paid plan)';Say '2  ChatGPT';Say '3  Grok';Write-Host '';$k=(Read-Host '  Type 1, 2 or 3 and press Enter').Trim();$who=@{'1'='claude';'2'='codex';'3'='grok'}[$k]}
 Set-Content $file $who -Encoding ascii
 if(-not(Get-Command $who -ErrorAction SilentlyContinue)){
  Say "Fetching $(@{claude='Claude Code from Anthropic';codex='Codex from OpenAI';grok='Grok Build from xAI'}[$who]). This happens once$(if($who -eq 'grok'){' and can take a few minutes'})."
  if($who -eq 'claude'){Invoke-Expression (Invoke-WebRequest -UseBasicParsing 'https://claude.ai/install.ps1').Content|Out-Null}elseif($who -eq 'grok'){Invoke-Expression (Invoke-RestMethod 'https://x.ai/cli/unified/install.ps1')|Out-Null}else{& (Join-Path (Split-Path $node) 'npm.cmd') install --silent --no-fund --no-audit --prefix (Join-Path $own 'codex') '@openai/codex'|Out-Null}
  if(-not(Get-Command $who -ErrorAction SilentlyContinue)){Stop-Here 'That did not work. Check your internet and start again.'}
 }
}catch{Stop-Here "Something went wrong: $($_.Exception.Message)"}
Say 'Your browser may ask you to sign in with your own account. After that, just say what you want to make.';Write-Host ''
& $node start\live.mjs --run $who
exit $LASTEXITCODE
