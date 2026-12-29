<?php
/** Zerlegt Bibelstellen über mehrere Kapitel in Stellen je Kapitel. */

// Hier meint "Judas 20-21" Verse, kein Kapitel.
const BUECHER_MIT_EINEM_KAPITEL = ['Obadja', 'Philemon', '2. Johannes', '3. Johannes', 'Judas'];

const BIBELSTELLE_KAPITELENDE = 999;

// Jedes Kapitel ist ein Abruf bei der Bibelquelle.
const BIBELSTELLE_MAX_KAPITEL = 10;

/**
 * @param callable(string): string $buchname löst Abkürzungen auf
 * @return array<int, array{stelle: string, suffix: ?string}>|null null, wenn die Stelle in einem Kapitel bleibt; leer, wenn sie zu lang ist
 */
function bibelstelleNachKapiteln(string $reference, callable $buchname): ?array {
    if (!preg_match('/^(.+?)\s+(\d.*)$/u', trim($reference), $m)) {
        return null;
    }
    [, $buch, $rest] = $m;

    if (preg_match('/^\d+\s*[-–—]\s*\d+$/u', $rest) && in_array($buchname($buch), BUECHER_MIT_EINEM_KAPITEL, true)) {
        return [['stelle' => "$buch 1," . preg_replace('/\s+/', '', $rest), 'suffix' => null]];
    }

    $abschnitte = [];
    // Nach dem Semikolon kann ein weiteres Kapitel folgen: "Jes 52,13–15; 53,1–12".
    foreach (preg_split('/;\s*(?=\d+\s*,)/u', $rest) as $teil) {
        if (!preg_match('/^(\d+)\s*,\s*(.+)$/u', trim($teil), $t)) {
            return null;
        }
        $kapitel = (int) $t[1];
        $verse = $t[2];

        if (!preg_match('/^(\d+)([a-z])?\s*[-–—]\s*(\d+)\s*,\s*(\d+)(.*)$/u', $verse, $g)) {
            $abschnitte[] = ['stelle' => "$buch $kapitel,$verse", 'suffix' => null];
            continue;
        }

        $letztes = (int) $g[3];
        if ($letztes <= $kapitel) {
            return null;
        }
        if ($letztes - $kapitel >= BIBELSTELLE_MAX_KAPITEL) {
            return [];
        }
        $abschnitte[] = ['stelle' => "$buch $kapitel,{$g[1]}-" . BIBELSTELLE_KAPITELENDE, 'suffix' => $g[2] ?: null];
        for ($k = $kapitel + 1; $k < $letztes; $k++) {
            $abschnitte[] = ['stelle' => "$buch $k,1-" . BIBELSTELLE_KAPITELENDE, 'suffix' => null];
        }
        $ende = ($g[4] === '1' ? '1' : "1-{$g[4]}") . $g[5];
        $abschnitte[] = ['stelle' => "$buch $letztes,$ende", 'suffix' => null];
    }

    return count($abschnitte) > 1 ? $abschnitte : null;
}

/**
 * @param array<int, array{kapitel: int, erster_vers: int, suffix: ?string, daten: array}> $teile
 * @param callable(string): array{partA: string, partB: string} $teilen
 * @return array{text: string, verses: array}
 */
function bibelabschnitteZusammenfuehren(array $teile, callable $teilen): array {
    $texte = [];
    $verse = [];

    foreach ($teile as $teil) {
        $text = $teil['daten']['text'];
        $eintraege = $teil['daten']['verses'] ?? null ?: [
            ['number' => $teil['erster_vers'], 'text' => $text, 'optional' => false, 'excluded' => false],
        ];

        // "15b" am Anfang: nur die zweite Hälfte des ersten Verses gehört dazu.
        if ($teil['suffix'] === 'b') {
            $haelfte = $teilen($eintraege[0]['text'])['partB'];
            $eintraege[0]['text'] = $haelfte;
            $eintraege[0]['suffix'] = 'b';
            $text = implode(' ', array_filter(array_column($eintraege, 'text')));
        }

        $texte[] = $text;
        foreach ($eintraege as $eintrag) {
            $eintrag['chapter'] = $teil['kapitel'];
            $verse[] = $eintrag;
        }
    }

    return ['text' => implode(' ', $texte), 'verses' => $verse];
}
