<?php
// Bibelstellen über Kapitelgrenzen. Aufruf: php tests/api/bibelstellen_test.php

require_once __DIR__ . '/../../api/lib/bibelstellen.php';

$failures = 0;

function gleich($name, $erwartet, $ist) {
    global $failures;
    $ok = $erwartet === $ist;
    echo ($ok ? 'ok   ' : 'FAIL ') . $name . "\n";
    if (!$ok) {
        $failures++;
        echo '     erwartet ' . json_encode($erwartet, JSON_UNESCAPED_UNICODE) . "\n     ist      " . json_encode($ist, JSON_UNESCAPED_UNICODE) . "\n";
    }
}

$buecher = ['Phlm' => 'Philemon', 'Jud' => 'Judas'];
$name = fn(string $buch): string => $buecher[$buch] ?? $buch;
$stellen = function (string $ref) use ($name) {
    $a = bibelstelleNachKapiteln($ref, $name);
    return $a === null ? null : array_map(fn($x) => $x['stelle'] . ($x['suffix'] ? '|' . $x['suffix'] : ''), $a);
};

foreach (['Johannes 3,16', '1. Mose 1,1-5', 'Psalm 24', 'Ps 80,2.3b.5–6.15–16', 'Jak 5,7–8(9–11)', 'Jer 14, 1(2)3–4', 'Mk 1,8b-10', 'Philemon 1', 'Johannes 5,1-2,4'] as $ref) {
    gleich("$ref bleibt in einem Kapitel", null, $stellen($ref));
}

gleich('zwei Kapitel', ['Jes 63,15-999', 'Jes 64,1-3'], $stellen('Jes 63,15–64,3'));
gleich('Teilvers am Ende', ['1. Mose 1,1-999', '1. Mose 2,1-4a'], $stellen('1. Mose 1,1-2,4a'));
gleich('Teilvers am Anfang', ['1. Mose 2,4-999|b', '1. Mose 3,1-3'], $stellen('1. Mose 2,4b-3,3'));
gleich('Kapitel dazwischen', ['Rut 1,2-999', 'Rut 2,1-999', 'Rut 3,1'], $stellen('Rut 1,2-3,1'));
gleich('Klammern nach der Grenze', ['Jona 1,1-999', 'Jona 2,1-2(3–10)11'], $stellen('Jona 1,1–2,2(3–10)11'));
gleich('Semikolon', ['Jes 52,13–15', 'Jes 53,1–12'], $stellen('Jes 52,13–15; 53,1–12'));
gleich('Buch mit einem Kapitel', ['Phlm 1,1-3'], $stellen('Phlm 1-3'));
gleich('mehr als zehn Kapitel', [], $stellen('Jesaja 1,1-66,24'));

$teilen = fn(string $text): array => ['partA' => 'erste;', 'partB' => 'zweite'];
$zusammen = bibelabschnitteZusammenfuehren([
    ['kapitel' => 2, 'erster_vers' => 4, 'suffix' => 'b', 'daten' => ['text' => 'erste; zweite fünf', 'verses' => [
        ['number' => 4, 'text' => 'erste; zweite', 'optional' => false, 'excluded' => false],
        ['number' => 5, 'text' => 'fünf', 'optional' => false, 'excluded' => false],
    ]]],
    ['kapitel' => 3, 'erster_vers' => 1, 'suffix' => null, 'daten' => ['text' => 'eins', 'verses' => null]],
], $teilen);
gleich('Text beider Kapitel', 'zweite fünf eins', $zusammen['text']);
gleich('Verse mit Kapitel', [[4, 2], [5, 2], [1, 3]], array_map(fn($v) => [$v['number'], $v['chapter']], $zusammen['verses']));

echo $failures === 0 ? "\nAlle Tests bestanden.\n" : "\n$failures fehlgeschlagen.\n";
exit($failures === 0 ? 0 : 1);
