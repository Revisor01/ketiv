#!/opt/venv/bin/python3
import requests
from bs4 import BeautifulSoup
import json
import sys
import re
from bible_scraper import BibleScraper
from bibleserver_links import generate_bibleserver_url

# Verfügbare Übersetzungen mit vollständigen Namen
TRANSLATIONS = {
    # Deutsche Übersetzungen
    'LUT': 'Lutherbibel 2017',
    'ELB': 'Elberfelder Bibel', 
    'HFA': 'Hoffnung für alle',
    'SLT': 'Schlachter 2000',
    'ZB': 'Zürcher Bibel',
    'GNB': 'Gute Nachricht Bibel 2018',
    'NGÜ': 'Neue Genfer Übersetzung',
    'EU': 'Einheitsübersetzung 2016',
    'NLB': 'Neues Leben. Die Bibel',
    'VXB': 'Volxbibel',
    'NeÜ': 'Neue evangelistische Übersetzung',
    
    # Funktionierende Fremdsprachen (getestet)
    'NIV': 'New International Version (English)',
    'ESV': 'English Standard Version (English)', 
    'LSG': 'Louis Segond 1910 (French)',
    
    # Weitere Fremdsprachen (nicht alle getestet)
    'NLT': 'New Living Translation (English)',
    'MSG': 'The Message (English)',
    'CEV': 'Contemporary English Version (English)',
    'GNT': 'Good News Translation (English)',
    'NKJV': 'New King James Version (English)',
    'KJV': 'King James Version (English)',
    'NASB': 'New American Standard Bible (English)',
    'CSB': 'Christian Standard Bible (English)',
    'BDS': 'Bible du Semeur (French)',
    'S21': 'Segond 21 (French)',
    'RVR60': 'Reina-Valera 1960 (Spanish)',
    'NVI': 'Nueva Versión Internacional (Spanish)',
    'DHH': 'Dios Habla Hoy (Spanish)',
    'RVR95': 'Reina-Valera 1995 (Spanish)',
    'LBLA': 'La Biblia de las Américas (Spanish)',
    'NVT': 'Nueva Traducción Viviente (Spanish)',
    
    # Deutsche alternative Übersetzungen
    'BIGS': 'Bibel in gerechter Sprache'
}

def extract_losungen_data():
    """Extrahiert die Losungsdaten von der Website"""
    
    url = 'https://www.losungen.de/'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (compatible; LosungenAPI/1.0)',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'de-DE,de;q=0.8,en-US;q=0.5,en;q=0.3',
        'Accept-Encoding': 'gzip, deflate'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            return {"error": f"HTTP {response.status_code}"}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Container finden
        watchword_div = soup.find('div', class_='tx_phipfelswatchword')
        if not watchword_div:
            return {"error": "tx_phipfelswatchword div not found"}
        
        wrapper = watchword_div.find('div', class_='watchwordWrapper')
        if not wrapper:
            return {"error": "watchwordWrapper div not found"}
        
        result = {
            "date": None,
            "losung": {"text": None, "reference": None, "testament": "AT"},
            "lehrtext": {"text": None, "reference": None, "testament": "NT"},
            "source": "Herrnhuter Losungen",
            "url": "https://www.losungen.de/"
        }
        
        # Datum extrahieren
        date_p = wrapper.find('p', class_='dateWrapper')
        if date_p:
            result["date"] = date_p.get_text().strip()
        
        # Losung extrahieren
        watchword_p = wrapper.find('p', class_='watchword')
        if watchword_p:
            full_text = watchword_p.get_text().strip()
            ref_span = watchword_p.find('span', class_='watchwordPassage')
            
            if ref_span:
                reference = ref_span.get_text().strip()
                # Text ohne Bibelstelle
                losung_text = full_text.replace(reference, '').strip()
                result["losung"]["text"] = losung_text
                result["losung"]["reference"] = reference
            else:
                result["losung"]["text"] = full_text
        
        # Lehrtext extrahieren
        instructive_p = wrapper.find('p', class_='instructiveText')
        if instructive_p:
            full_text = instructive_p.get_text().strip()
            ref_span = instructive_p.find('span', class_='instructiveTextPassage')
            
            if ref_span:
                reference = ref_span.get_text().strip()
                # Text ohne Bibelstelle
                lehrtext_text = full_text.replace(reference, '').strip()
                result["lehrtext"]["text"] = lehrtext_text
                result["lehrtext"]["reference"] = reference
            else:
                result["lehrtext"]["text"] = full_text
        
        return result
        
    except Exception as e:
        return {"error": str(e)}

def get_bible_text_from_bibleserver(reference, translation='LUT'):
    """Lädt eine Bibelstelle von ERF Bibleserver, None wenn sie dort fehlt"""
    scraper = BibleScraper()
    parsed = scraper.parse_reference(reference)
    result = scraper.scrape_bibleserver(parsed, translation) if parsed else None
    return result['text'] if result else None

def get_bible_text_from_bigs(reference):
    """Lädt eine Bibelstelle aus der Bibel in gerechter Sprache, None wenn sie dort fehlt"""
    bible = BibleScraper()
    parsed = bible.parse_reference(reference)
    result = bible.scrape_bigs(parsed) if parsed else None
    return result['text'] if result else None

def build_base_from_args(losung_ref, lehrtext_ref, losung_text, lehrtext_text, date_str):
    """Baut die Basisdaten aus übergebenen Argumenten statt sie zu scrapen"""
    return {
        "date": date_str,
        "losung": {"text": losung_text, "reference": losung_ref, "testament": "AT"},
        "lehrtext": {"text": lehrtext_text, "reference": lehrtext_ref, "testament": "NT"},
        "source": "Herrnhuter Losungen",
        "url": "https://www.losungen.de/"
    }

def main():
    # Kommandozeilenargumente lesen
    translation = sys.argv[1] if len(sys.argv) > 1 else 'LUT'

    # Validiere Übersetzung
    if translation not in TRANSLATIONS:
        error_result = {
            "error": f"Unsupported translation: {translation}",
            "available_translations": TRANSLATIONS
        }
        print(json.dumps(error_result, ensure_ascii=False))
        return

    # Aufruf: scraper.py <TRANS> <losung_ref> <lehrtext_ref> <losung_text> <lehrtext_text> [datum]
    if len(sys.argv) >= 6:
        result = build_base_from_args(
            sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5],
            sys.argv[6] if len(sys.argv) > 6 else None
        )
    else:
        result = extract_losungen_data()

    if result and not result.get('error'):
        # Übersetzungsinformationen hinzufügen
        result['translation'] = {
            'code': translation,
            'name': TRANSLATIONS[translation],
            'language': 'German' if translation in ['LUT', 'ELB', 'HFA', 'SLT', 'ZB', 'GNB', 'NGÜ', 'EU', 'NLB', 'VXB', 'NeÜ', 'BIGS'] else 'Other'
        }
        
        # ERF Bibleserver URLs für alle Übersetzungen hinzufügen (auch LUT)
        if result['losung']['reference']:
            losung_url = generate_bibleserver_url(result['losung']['reference'], translation)
            if losung_url:
                result['losung']['bibleserver_url'] = losung_url
        
        if result['lehrtext']['reference']:
            lehrtext_url = generate_bibleserver_url(result['lehrtext']['reference'], translation)
            if lehrtext_url:
                result['lehrtext']['bibleserver_url'] = lehrtext_url
        
        # Bibeltexte in gewünschter Übersetzung laden, falls nicht LUT
        if translation != 'LUT':
            if result['losung']['reference']:
                bible_text = None
                
                # Spezielle Behandlung für BIGS
                if translation == 'BIGS':
                    bible_text = get_bible_text_from_bigs(result['losung']['reference'])
                    source = 'Bibel in gerechter Sprache'
                else:
                    bible_text = get_bible_text_from_bibleserver(result['losung']['reference'], translation)
                    source = 'ERF Bibleserver'
                
                if bible_text:
                    result['losung']['text'] = bible_text
                    result['losung']['translation_source'] = source
                    
                    # URL für BIGS vs ERF Bibleserver
                    if translation == 'BIGS':
                        # Parse Referenz für BIGS URL
                        ref_parts = result['losung']['reference'].split(' ')
                        book_name = ' '.join(ref_parts[:-1])
                        chapter_verse = ref_parts[-1].split(',')
                        chapter = chapter_verse[0]
                        verse = chapter_verse[1].split('-')[0] if len(chapter_verse) > 1 else '1'
                        
                        # Buchkürzel für BIGS URL
                        book_mappings = {
                            'Genesis': 'Gen', '1. Mose': 'Gen', 'Exodus': 'Ex', '2. Mose': 'Ex',
                            'Levitikus': 'Lev', '3. Mose': 'Lev', 'Numeri': 'Num', '4. Mose': 'Num',
                            'Deuteronomium': 'Dtn', '5. Mose': 'Dtn', 'Josua': 'Jos', 'Richter': 'Ri',
                            'Rut': 'Rut', '1. Samuel': '1-Sam', '2. Samuel': '2-Sam',
                            '1. Könige': '1-Koen', '2. Könige': '2-Koen', '1. Chronik': '1-Chr', '2. Chronik': '2-Chr',
                            'Esra': 'Esr', 'Nehemia': 'Neh', 'Ester': 'Est', 'Hiob': 'Hiob', 'Job': 'Hiob',
                            'Psalm': 'Ps', 'Psalmen': 'Ps', 'Sprichwörter': 'Spr', 'Prediger': 'Koh',
                            'Hoheslied': 'Hld', 'Jesaja': 'Jes', 'Jeremia': 'Jer', 'Klagelieder': 'Klgl',
                            'Hesekiel': 'Ez-Hes', 'Ezechiel': 'Ez-Hes', 'Daniel': 'Dan', 'Hosea': 'Hos',
                            'Joel': 'Joel', 'Amos': 'Am', 'Obadja': 'Ob', 'Jona': 'Jona', 'Micha': 'Mi',
                            'Nahum': 'Nah', 'Habakuk': 'Hab', 'Zefanja': 'Zef', 'Haggai': 'Hag',
                            'Sacharja': 'Sach', 'Maleachi': 'Mal',
                            'Matthäus': 'Mt', 'Markus': 'Mk', 'Lukas': 'Lk', 'Johannes': 'Joh',
                            'Apostelgeschichte': 'Apg', 'Römer': 'Roem', '1. Korinther': '1-Kor',
                            '2. Korinther': '2-Kor', 'Galater': 'Gal', 'Epheser': 'Eph', 'Philipper': 'Phil',
                            'Kolosser': 'Kol', '1. Thessalonicher': '1-Thess', '2. Thessalonicher': '2-Thess',
                            '1. Timotheus': '1-Tim', '2. Timotheus': '2-Tim', 'Titus': 'Tit',
                            'Philemon': 'Phlm', 'Hebräer': 'Hebr', 'Jakobus': 'Jak', '1. Petrus': '1-Petr',
                            '2. Petrus': '2-Petr', '1. Johannes': '1-Joh', '2. Johannes': '2-Joh',
                            '3. Johannes': '3-Joh', 'Judas': 'Jud', 'Offenbarung': 'Offb-Apk'
                        }
                        book_abbrev = book_mappings.get(book_name, book_name)
                        result['losung']['bibleserver_url'] = f"https://www.bibel-in-gerechter-sprache.de/die-bibel/bigs-online/?{book_abbrev}/{chapter}/{verse}/"
                    else:
                        result['losung']['bibleserver_url'] = f"https://www.bibleserver.com/{translation}/{result['losung']['reference'].replace(' ', '').replace(',', ',')}"
            
            if result['lehrtext']['reference']:
                bible_text = None
                
                # Spezielle Behandlung für BIGS
                if translation == 'BIGS':
                    bible_text = get_bible_text_from_bigs(result['lehrtext']['reference'])
                    source = 'Bibel in gerechter Sprache'
                else:
                    bible_text = get_bible_text_from_bibleserver(result['lehrtext']['reference'], translation)
                    source = 'ERF Bibleserver'
                
                if bible_text:
                    result['lehrtext']['text'] = bible_text
                    result['lehrtext']['translation_source'] = source
                    
                    # URL für BIGS vs ERF Bibleserver
                    if translation == 'BIGS':
                        # Parse Referenz für BIGS URL
                        ref_parts = result['lehrtext']['reference'].split(' ')
                        book_name = ' '.join(ref_parts[:-1])
                        chapter_verse = ref_parts[-1].split(',')
                        chapter = chapter_verse[0]
                        verse = chapter_verse[1].split('-')[0] if len(chapter_verse) > 1 else '1'
                        
                        # Buchkürzel für BIGS URL
                        book_mappings = {
                            'Genesis': 'Gen', '1. Mose': 'Gen', 'Exodus': 'Ex', '2. Mose': 'Ex',
                            'Levitikus': 'Lev', '3. Mose': 'Lev', 'Numeri': 'Num', '4. Mose': 'Num',
                            'Deuteronomium': 'Dtn', '5. Mose': 'Dtn', 'Josua': 'Jos', 'Richter': 'Ri',
                            'Rut': 'Rut', '1. Samuel': '1-Sam', '2. Samuel': '2-Sam',
                            '1. Könige': '1-Koen', '2. Könige': '2-Koen', '1. Chronik': '1-Chr', '2. Chronik': '2-Chr',
                            'Esra': 'Esr', 'Nehemia': 'Neh', 'Ester': 'Est', 'Hiob': 'Hiob', 'Job': 'Hiob',
                            'Psalm': 'Ps', 'Psalmen': 'Ps', 'Sprichwörter': 'Spr', 'Prediger': 'Koh',
                            'Hoheslied': 'Hld', 'Jesaja': 'Jes', 'Jeremia': 'Jer', 'Klagelieder': 'Klgl',
                            'Hesekiel': 'Ez-Hes', 'Ezechiel': 'Ez-Hes', 'Daniel': 'Dan', 'Hosea': 'Hos',
                            'Joel': 'Joel', 'Amos': 'Am', 'Obadja': 'Ob', 'Jona': 'Jona', 'Micha': 'Mi',
                            'Nahum': 'Nah', 'Habakuk': 'Hab', 'Zefanja': 'Zef', 'Haggai': 'Hag',
                            'Sacharja': 'Sach', 'Maleachi': 'Mal',
                            'Matthäus': 'Mt', 'Markus': 'Mk', 'Lukas': 'Lk', 'Johannes': 'Joh',
                            'Apostelgeschichte': 'Apg', 'Römer': 'Roem', '1. Korinther': '1-Kor',
                            '2. Korinther': '2-Kor', 'Galater': 'Gal', 'Epheser': 'Eph', 'Philipper': 'Phil',
                            'Kolosser': 'Kol', '1. Thessalonicher': '1-Thess', '2. Thessalonicher': '2-Thess',
                            '1. Timotheus': '1-Tim', '2. Timotheus': '2-Tim', 'Titus': 'Tit',
                            'Philemon': 'Phlm', 'Hebräer': 'Hebr', 'Jakobus': 'Jak', '1. Petrus': '1-Petr',
                            '2. Petrus': '2-Petr', '1. Johannes': '1-Joh', '2. Johannes': '2-Joh',
                            '3. Johannes': '3-Joh', 'Judas': 'Jud', 'Offenbarung': 'Offb-Apk'
                        }
                        book_abbrev = book_mappings.get(book_name, book_name)
                        result['lehrtext']['bibleserver_url'] = f"https://www.bibel-in-gerechter-sprache.de/die-bibel/bigs-online/?{book_abbrev}/{chapter}/{verse}/"
                    else:
                        result['lehrtext']['bibleserver_url'] = f"https://www.bibleserver.com/{translation}/{result['lehrtext']['reference'].replace(' ', '').replace(',', ',')}"
        
        # Für LUT: Original-Quelle markieren
        if translation == 'LUT':
            result['losung']['translation_source'] = 'Herrnhuter Losungen'
            result['lehrtext']['translation_source'] = 'Herrnhuter Losungen'
    
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    main()