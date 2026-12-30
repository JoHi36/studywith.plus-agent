"""Schmales geschütztes Leerzeichen zwischen Wert und Einheit in neu verfasstem Klartext.
Nie auf Antwortschlüssel, Markup, Code, Medien, Identifikatoren oder Originalquellen anwenden.
"""
from copy import deepcopy
import re
_EINHEITEN=(
 '% ‰ ° °C °F K Pa hPa kPa MPa GPa bar mbar mmHg cmH₂O mmH₂O Torr atm '
 'µN mN N kN mN/m N/m N/m² N·m Nm Hz kHz MHz GHz dB Bq kBq MBq Gy mGy Sv mSv µSv '
 'µm nm mm cm m km mm² cm² m² mm³ cm³ m³ L mL µL µs ms s min h ms⁻¹ '
 'mm/s cm/s m/s km/h m/s² mL/s L/s L/min mL/min µL/min m³/s mmHg·min/L '
 'mL/mmHg L/mmHg L/kPa kg/m³ g/cm³ g/mL g/L µg mg g kg mg/dL mol µmol mmol mmol/L mol/L '
 'J mJ µJ kJ eV keV MeV J/m² J/mol kJ/mol W mW kW A mA µA V mV µV Ω kΩ MΩ C µC F µF pF Pa·s mPa·s'
).split()
_UNIT='|'.join(map(re.escape,sorted(_EINHEITEN,key=lambda u:(-len(u),u))))
_WERT=re.compile(r'(?<![\w.,])([+−-]?[0-9]+(?:[ \u202f][0-9]{3})*(?:[,.][0-9]+)?) ('+_UNIT+r')(?![\w/⁰¹²³⁴⁵⁶⁷⁸⁹⁻·-])')
def messwert(text):
 if not isinstance(text,str):raise ValueError('Klartext erwartet')
 if len(text)>8000:raise ValueError('Zu langer Text')
 def ersatz(m):
  wert=m[1].replace(' ','\u202f')
  if len(wert)+len(m[2])>15:return m[0]
  return wert+'\u202f'+m[2]
 return _WERT.sub(ersatz,text)
def neue_fragen(aufgabe):
 """Nur die question-Felder neu geschriebener Fragen. Keine Lösung oder Eingabe ersetzen."""
 a=deepcopy(aufgabe)
 for st in [a,*a.get('stufen',[])]:
  if 'question' in st:
   s=st['question']
   if isinstance(s,str)and not any(x in s for x in ('<','>',chr(96),'\\','://','$','[[','{{','![')):
    st['question']=messwert(s)
 return a
