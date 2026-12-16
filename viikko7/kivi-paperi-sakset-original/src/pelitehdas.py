from kps_pelaaja_vs_pelaaja import KPSPelaajaVsPelaaja
from kps_tekoaly import KPSTekoaly
from kps_parempi_tekoaly import KPSParempiTekoaly


def luo_peli(valinta):
    pelityypit = (
        ("a", KPSPelaajaVsPelaaja),
        ("b", KPSTekoaly),
        ("c", KPSParempiTekoaly),
    )
    for tunnus, pelityyppi in pelityypit:
        if valinta.endswith(tunnus):
            return pelityyppi()
    return None
