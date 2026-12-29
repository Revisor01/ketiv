<?php
// Sonntage zwischen Epiphanias und Passionszeit in sql/. Aufruf: php tests/api/kirchenjahr_test.php

$failures = 0;

function gleich($name, $erwartet, $ist) {
    global $failures;
    $ok = $erwartet === $ist;
    echo ($ok ? 'ok   ' : 'FAIL ') . $name . ($ok ? '' : ': erwartet ' . json_encode($erwartet, JSON_UNESCAPED_UNICODE) . ', ist ' . json_encode($ist, JSON_UNESCAPED_UNICODE)) . "\n";
    if (!$ok) {
        $failures++;
    }
}

function ostersonntag(int $jahr): DateTimeImmutable {
    [$a, $b, $c] = [$jahr % 19, intdiv($jahr, 100), $jahr % 100];
    $h = (19 * $a + $b - intdiv($b, 4) - intdiv($b - intdiv($b + 8, 25) + 1, 3) + 15) % 30;
    $l = (32 + 2 * ($b % 4) + 2 * intdiv($c, 4) - $h - $c % 4) % 7;
    $n = $h + $l - 7 * intdiv($a + 11 * $h + 22 * $l, 451) + 114;
    return new DateTimeImmutable(sprintf('%04d-%02d-%02d', $jahr, intdiv($n, 31), $n % 31 + 1));
}

foreach (['2024-2025', '2025-2026', '2026-2027'] as $kirchenjahr) {
    $sql = file_get_contents(__DIR__ . "/../../sql/$kirchenjahr.sql");
    preg_match_all("/^\('\d+@liturgischerkalender', '([^']+)', '(\d{4}-\d\d-\d\d)'/m", $sql, $treffer, PREG_SET_ORDER);
    $tage = [];
    foreach ($treffer as [, $name, $datum]) {
        $tage[$datum][] = $name;
    }

    $jahr = (int) substr($kirchenjahr, 5);
    $ostern = ostersonntag($jahr);
    $estomihi = $ostern->modify('-49 days')->format('Y-m-d');
    // Seit 2018 endet die Epiphaniaszeit an Lichtmess, früher liegende Vorfastensonntage entfallen.
    $letzter = (new DateTimeImmutable("$jahr-02-03"))->modify('last sunday')->format('Y-m-d');

    gleich("$kirchenjahr Ostern", ['Ostersonntag'], $tage[$ostern->format('Y-m-d')] ?? null);
    gleich("$kirchenjahr Estomihi", ['Estomihi'], $tage[$estomihi] ?? null);
    gleich("$kirchenjahr letzter Sonntag nach Epiphanias", ['letzter So. nach Epiphanias'], $tage[$letzter] ?? null);

    $nummer = 1;
    for ($tag = (new DateTimeImmutable("$jahr-01-06"))->modify('next sunday'); $tag->format('Y-m-d') < $letzter; $tag = $tag->modify('+7 days')) {
        gleich("$kirchenjahr $nummer. Sonntag nach Epiphanias", ["$nummer. So. nach Epiphanias"], $tage[$tag->format('Y-m-d')] ?? null);
        $nummer++;
    }
    foreach (['Septuagesimä' => 63, 'Sexagesimä' => 56] as $name => $abstand) {
        $datum = $ostern->modify("-$abstand days")->format('Y-m-d');
        gleich("$kirchenjahr $name", $datum > $letzter, in_array($name, $tage[$datum] ?? [], true));
    }
}

echo $failures === 0 ? "\nAlle Tests bestanden.\n" : "\n$failures fehlgeschlagen.\n";
exit($failures === 0 ? 0 : 1);
