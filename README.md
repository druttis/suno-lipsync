# Suno Lip Sync för Codex

Skapa en Rhubarb JSON-fil per sångspår direkt från en Suno-export. Analysen körs lokalt med FFmpeg och Rhubarb. Du behöver inget Java-projekt.

## Installera för alla dina projekt

1. Installera [Python 3.10 eller senare](https://www.python.org/downloads/) och [FFmpeg](https://ffmpeg.org/download.html). På Windows kan du använda `winget install Gyan.FFmpeg`.
2. [Hämta Rhubarb Lip Sync 1.14.0](https://github.com/DanielSWolf/rhubarb-lip-sync/releases/tag/v1.14.0) för ditt operativsystem. Packa upp hela arkivet och behåll mappen `res` bredvid programmet.
3. Lägg katalogerna med programmen i PATH. Alternativt kan du ange fullständiga sökvägar i miljövariablerna RHUBARB och FFMPEG. Exempel för Windows PowerShell, anpassa sökvägen först.

   ```powershell
   [Environment]::SetEnvironmentVariable("RHUBARB", "C:\Tools\Rhubarb\rhubarb.exe", "User")
   ```

4. Be Codex installera skillen med följande instruktion.

   > Använd $skill-installer för att installera https://github.com/druttis/suno-lipsync/tree/main/skills/suno-lipsync i min personliga Codex-katalog.

   Du kan också [ladda ner ZIP](https://github.com/druttis/suno-lipsync/archive/refs/heads/main.zip), packa upp och kopiera hela undermappen `skills/suno-lipsync` till `~/.codex/skills/suno-lipsync`. På Windows ska filen då ligga i `%USERPROFILE%\.codex\skills\suno-lipsync\SKILL.md`. Om du har satt CODEX_HOME använder du dess skills-katalog.
5. Starta om Codex så att nya miljövariabler och skillen läses in.

## Användning

Lägg en låt per mapp. Behåll gärna originalmixen tillsammans med stems.zip. Du kan också använda uppackade spår eller en enskild ljudfil. lyrics.txt och styles.txt är valfria och används inte i analysen.

```text
Min låt/
  Min låt.mp3
  stems.zip
    01 Vocals.mp3
    02 Backing Vocals.mp3
```

> Jag behöver munrörelser för låten i mappen Min låt.

Om det finns flera sångspår frågar Codex vilka du vill använda. Välj båda för att få separata JSON-filer i låtens undermapp `lipsync/`. Befintliga filer skrivs aldrig över.

Varje post i `mouthCues` har start och slut i sekunder samt en munposition. Tiden räknas från spårets början, inklusive inledande tystnad. Använd spår med samma startpunkt som mixen. För ZIP-spår anger `metadata.soundFile` arkivnamn och intern sökväg, exempelvis `stems.zip!/01 Vocals.mp3`. Kontrollera synken vid långa toner och överlappande röster.

## Testa utan Codex

Kör från repots rot. Första kommandot listar spåren. Byt ut numren i det andra mot de du vill analysera.

```sh
python skills/suno-lipsync/scripts/lipsync.py "Min låt"
python skills/suno-lipsync/scripts/lipsync.py "Min låt" --tracks 2 3
```

Använd python3 om det är namnet på din Python-installation. Inga extra Python-paket behövs. Testat i Windows med en simulerad export.
