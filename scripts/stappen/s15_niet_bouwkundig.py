"""Stap 15: niet-bouwkundige details. Volgens de besluiten van 21-12-2026 komen ze niet in het model;
deze module meldt ze alleen, zodat het rapport compleet is."""
import kern

STAP = "15"
TITEL = "Niet bouwkundig"


def bouw(m: kern.Model):
    m.detail(92, "niet", "losse tafel met kleed en stoelen voor de veranda (p4): besluit 21-12-2026, niet in het model")
    m.detail(151, "niet", "mos/groene aanslag en bladeren (p5): besluit 21-12-2026, gebouw netjes onderhouden")
    m.detail(152, "niet", "kamerplant achter het erkerraam (p5): besluit 21-12-2026, niet in het model")
