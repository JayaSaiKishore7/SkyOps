from src.database import SessionLocal
from src.models import Airport

airports = [
    Airport(code="NCE", name="Nice Côte d'Azur", city="Nice", country="France", latitude=43.6584, longitude=7.2159),
    Airport(code="MRS", name="Marseille Provence", city="Marseille", country="France", latitude=43.4393, longitude=5.2214),
    Airport(code="CDG", name="Paris Charles de Gaulle", city="Paris", country="France", latitude=49.0097, longitude=2.5479),
    Airport(code="ORY", name="Paris Orly", city="Paris", country="France", latitude=48.7262, longitude=2.3652),
    Airport(code="LHR", name="London Heathrow", city="London", country="United Kingdom", latitude=51.4700, longitude=-0.4543),
    Airport(code="DXB", name="Dubai International", city="Dubai", country="United Arab Emirates", latitude=25.2532, longitude=55.3657),
    Airport(code="DEL", name="Indira Gandhi International", city="Delhi", country="India", latitude=28.5562, longitude=77.1000),
]

with SessionLocal() as session:
    for airport in airports:
        session.merge(airport)
    session.commit()
    print("Saved", len(airports), "airports")