"""Auslesen der Bibelquellen gegen nachgebaute Seiten. Aufruf: python3 -m unittest discover tests/scraper"""

import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'api'))

import bible_scraper
import scraper


def vers(kennung, nummern, text):
    klassen = ' '.join(f'v{kennung}{n:03d} v{n}' for n in nummern)
    anzeige = '-'.join(f'<span>{n}</span>' for n in nummern)
    return (f'<span class="verse scroll-elem {klassen}"><span class="verse-number">'
            f'<span class="verse-number__group">{anzeige}</span></span><span class="verse-content">'
            f'<span class="verse-content--hover">{text}</span></span></span>')


def antwort(html, status=200):
    return mock.Mock(status_code=status, text=f'<html><body>{html}</body></html>')


class Bibleserver(unittest.TestCase):
    def hole(self, html, stelle, uebersetzung='ELB'):
        s = bible_scraper.BibleScraper()
        with mock.patch.object(bible_scraper.requests, 'get', return_value=antwort(html)):
            return s.scrape_bibleserver(s.parse_reference(stelle), uebersetzung)

    def losung(self, html, stelle):
        with mock.patch.object(bible_scraper.requests, 'get', return_value=antwort(html)):
            return scraper.get_bible_text_from_bibleserver(stelle, 'ELB')

    def test_tageslosung_verwechselt_versnummer_nicht_mit_der_kennung(self):
        # Die Kennung v43015001 enthält "v4", gemeint ist aber Vers 4.
        seite = ''.join(vers('43015', [n], f'Text {n}.') for n in range(1, 6))
        self.assertEqual(self.losung(seite, 'Johannes 15,4'), 'Text 4.')
        self.assertEqual(self.losung(seite, 'Johannes 15,4-5'), 'Text 4. Text 5.')

    def test_tageslosung_mit_gereihten_versen(self):
        seite = ''.join(vers('19107', [n], f'Text {n}.') for n in range(1, 17))
        self.assertEqual(self.losung(seite, 'Psalm 107,10.13.15'), 'Text 10. Text 13. Text 15.')
        self.assertEqual(self.losung(seite, 'Psalm 107,2.4-5'), 'Text 2. Text 4. Text 5.')

    def test_fehlt_der_vers_gibt_es_keinen_ersatz(self):
        self.assertIsNone(self.losung(vers('43015', [1], 'Text 1.'), 'Johannes 15,4'))

    def test_zusammengefasste_verse_nur_einmal(self):
        seite = vers('43005', [2], 'Zwei.') + vers('43005', [3, 4], 'Drei und vier.<sup class="footnote">[1]</sup>') + vers('43005', [5], 'Fünf.')
        ergebnis = self.hole(seite, 'Johannes 5,2-5')
        self.assertEqual(ergebnis['text'], 'Zwei. Drei und vier. Fünf.')
        self.assertEqual([v['number'] for v in ergebnis['verses']], [2, 3, 5])
        self.assertEqual(self.hole(seite, 'Johannes 5,4')['text'], 'Drei und vier.')

    def test_ergaenzungen_in_klammern_bleiben(self):
        seite = vers('46011', [12], 'die Frau vom Mann [kommt], so ⟨auch⟩ er[2] , ╵ja')
        self.assertEqual(self.hole(seite, '1. Korinther 11,12')['text'], 'die Frau vom Mann kommt, so auch er, ja')

    def test_bereich_bis_kapitelende(self):
        seite = ''.join(vers('23063', [n], f'T{n}') for n in range(1, 20))
        self.assertEqual([v['number'] for v in self.hole(seite, 'Jesaja 63,15-999')['verses']], [15, 16, 17, 18, 19])


class Bigs(unittest.TestCase):
    def hole(self, seiten, stelle):
        s = bible_scraper.BibleScraper()
        with mock.patch.object(bible_scraper.requests, 'get', side_effect=[antwort(x) for x in seiten]) as get:
            return s.scrape_bigs(s.parse_reference(stelle)), get.call_count

    def test_verse_mit_zeilen_glossar_und_fussnote(self):
        seite = ('<div class="bibeltext"><span class="vers">6</span>Erste Zeile,<br>zweite <a class="glossar-link">°Güte</a>.<br> '
                 '<span class="vers">7</span>Sieben<button class="js-tooltip"> (702)</button>, <span class="nowrap"><span class="gott_at">Lebendige</span></span>.'
                 '*[FN2_Notiz ohne Ende <span class="vers">8</span>Acht.<div class="pageNavigation">weiter</div></div>')
        ergebnis, abrufe = self.hole([seite], 'Psalm 69,6-7')
        self.assertEqual(ergebnis['text'], 'Erste Zeile, zweite Güte. Sieben, Lebendige.')
        self.assertEqual(abrufe, 1)

    def test_tageslosung_liest_das_aktuelle_seitengeruest(self):
        seite = '<div class="bibeltext"><span class="vers">6</span>Sechs.<br> <span class="vers">7</span>Sieben.</div>'
        with mock.patch.object(bible_scraper.requests, 'get', return_value=antwort(seite)):
            self.assertEqual(scraper.get_bible_text_from_bigs('Psalm 69,6'), 'Sechs.')
            self.assertIsNone(scraper.get_bible_text_from_bigs('Psalm 69,9'))

    def test_langes_kapitel_ueber_mehrere_seiten(self):
        def seite(von, bis, weiter):
            verse = ''.join(f'<span class="vers">{n}</span>T{n} ' for n in range(von, bis + 1))
            return f'<a class="blaettern weiter" href="/bigs-online/?{weiter}">weiter »</a><div class="bibeltext">{verse}</div>'
        ergebnis, abrufe = self.hole([seite(24, 25, 'Lk/1/26'), seite(26, 27, 'Lk/2/1')], 'Lukas 1,24-999')
        self.assertEqual(ergebnis['text'], 'T24 T25 T26 T27')
        self.assertEqual(abrufe, 2)

    def test_fehlt_der_vers_gibt_es_keinen_text(self):
        self.assertIsNone(self.hole(['<div class="bibeltext"><span class="vers">1</span>Eins.</div>'], 'Psalm 23,9')[0])


if __name__ == '__main__':
    unittest.main()
