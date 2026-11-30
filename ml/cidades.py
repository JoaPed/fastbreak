"""Onde joga cada equipa: coordenadas do pavilhão, fuso horário (horas em relação a UTC, sem a hora de verão),
conferência e altitude em metros. Serve para as colunas de viagem (km, fusos, altitude)."""
import math

EQUIPAS = {
    #      lat,     lon,     fuso, conf, altitude
    'ATL': (33.757, -84.396, -5, 'E', 320),
    'BOS': (42.366, -71.062, -5, 'E', 5),
    'BKN': (40.683, -73.975, -5, 'E', 10),
    'CHA': (35.225, -80.839, -5, 'E', 230),
    'CHI': (41.881, -87.674, -6, 'E', 180),
    'CLE': (41.497, -81.688, -5, 'E', 200),
    'DAL': (32.790, -96.810, -6, 'W', 140),
    'DEN': (39.749, -105.008, -7, 'W', 1600),
    'DET': (42.341, -83.055, -5, 'E', 190),
    'GSW': (37.768, -122.388, -8, 'W', 5),
    'HOU': (29.751, -95.362, -6, 'W', 15),
    'IND': (39.764, -86.156, -5, 'E', 220),
    'LAC': (33.945, -118.343, -8, 'W', 30),
    'LAL': (34.043, -118.267, -8, 'W', 90),
    'MEM': (35.138, -90.051, -6, 'W', 80),
    'MIA': (25.781, -80.188, -5, 'E', 2),
    'MIL': (43.045, -87.917, -6, 'E', 190),
    'MIN': (44.979, -93.276, -6, 'W', 260),
    'NOP': (29.949, -90.082, -6, 'W', 2),
    'NYK': (40.751, -73.993, -5, 'E', 10),
    'OKC': (35.463, -97.515, -6, 'W', 370),
    'ORL': (28.539, -81.384, -5, 'E', 30),
    'PHI': (39.901, -75.172, -5, 'E', 10),
    'PHX': (33.446, -112.071, -7, 'W', 330),
    'POR': (45.532, -122.667, -8, 'W', 15),
    'SAC': (38.580, -121.500, -8, 'W', 10),
    'SAS': (29.427, -98.438, -6, 'W', 200),
    'TOR': (43.643, -79.379, -5, 'E', 80),
    'UTA': (40.768, -111.901, -7, 'W', 1300),
    'WAS': (38.898, -77.021, -5, 'E', 20),
}


def km(a, b):
    """Distância em km entre os pavilhões de duas equipas (em linha reta)."""
    (la1, lo1, *_), (la2, lo2, *_) = EQUIPAS[a], EQUIPAS[b]
    p1, p2, dl, dn = math.radians(la1), math.radians(la2), math.radians(la2 - la1), math.radians(lo2 - lo1)
    h = math.sin(dl / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dn / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))
