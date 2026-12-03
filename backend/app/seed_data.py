from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.models import Category, Question

DATA = [
    ("Quantum Computing & AI Pioneers", "Qubits, entanglement and the pioneers of computing.", "Science & Tech", [
        ("What is the basic unit of quantum information?", ["Bit", "Qubit", "Byte", "Pixel"], 1, "easy",
         "A qubit can hold a superposition of 0 and 1."),
        ("Who is known for the Turing machine concept?", ["Alan Turing", "Charles Babbage", "John von Neumann", "Claude Shannon"], 0, "easy",
         "Alan Turing described the Turing machine in 1936."),
        ("Which phenomenon links the states of two particles across distance?", ["Superposition", "Decoherence", "Entanglement", "Tunneling"], 2, "medium",
         "Entangled particles share correlated states."),
        ("What does the Turing Test evaluate?", ["Processor speed", "Human-like conversation by a machine", "Memory capacity", "Battery life"], 1, "medium",
         "It checks whether a machine can pass as human in conversation."),
        ("Which algorithm factors large integers efficiently on a quantum computer?", ["Grover's algorithm", "Dijkstra's algorithm", "Shor's algorithm", "Euclid's algorithm"], 2, "hard",
         "Shor's algorithm threatens classical public key cryptography."),
        ("Which term describes a quantum state losing coherence to its environment?", ["Decoherence", "Entanglement", "Interference", "Superposition"], 0, "hard",
         "Decoherence is why quantum states are hard to preserve."),
    ]),
    ("World History: Turning Points", "Events that reshaped governments and societies.", "History & Culture", [
        ("In which year did World War II end?", ["1939", "1945", "1918", "1950"], 1, "easy",
         "The war ended in 1945."),
        ("Which civilization built the pyramids of Giza?", ["Romans", "Greeks", "Ancient Egyptians", "Mayans"], 2, "easy",
         "The Giza pyramids were built by ancient Egyptians."),
        ("The Peace of Westphalia in 1648 is linked to which idea?", ["Divine right of kings", "State sovereignty", "Free trade", "Colonial expansion"], 1, "medium",
         "It laid the foundation of the modern sovereign state system."),
        ("Which event began in 1789 in France?", ["Industrial Revolution", "French Revolution", "Reformation", "Crimean War"], 1, "medium",
         "The French Revolution began in 1789."),
        ("Which treaty ended the First World War with Germany in 1919?", ["Treaty of Versailles", "Treaty of Paris", "Treaty of Tordesillas", "Treaty of Utrecht"], 0, "hard",
         "The Treaty of Versailles was signed in 1919."),
        ("Who was the first emperor of unified China?", ["Kublai Khan", "Qin Shi Huang", "Emperor Wu", "Sun Yat-sen"], 1, "hard",
         "Qin Shi Huang unified China in 221 BCE."),
    ]),
    ("Logic & Mathematics", "Arithmetic, algebra, logic and graphs.", "Logic & Math", [
        ("What is 12 multiplied by 8?", ["96", "86", "108", "88"], 0, "easy", "12 x 8 = 96."),
        ("What comes next: 2, 4, 8, 16, ?", ["24", "32", "30", "20"], 1, "easy", "Each number doubles."),
        ("What is the derivative of x squared?", ["x", "2x", "x squared", "2"], 1, "medium", "The power rule gives 2x."),
        ("In Boolean logic, what is TRUE AND FALSE?", ["TRUE", "FALSE", "NULL", "Undefined"], 1, "medium",
         "AND is true only when both inputs are true."),
        ("How many edges does a complete graph with 5 vertices have?", ["8", "10", "12", "15"], 1, "hard",
         "It is 5 choose 2, which equals 10."),
        ("What is the sum of the interior angles of a hexagon?", ["540 degrees", "720 degrees", "900 degrees", "1080 degrees"], 1, "hard",
         "(6 - 2) x 180 = 720 degrees."),
    ]),
    ("Modern Architecture & Design", "Artists, architects and design movements.", "Art & Design", [
        ("Who painted the Mona Lisa?", ["Michelangelo", "Leonardo da Vinci", "Raphael", "Van Gogh"], 1, "easy",
         "Leonardo da Vinci painted it in the early 1500s."),
        ("Which are the traditional primary colors in painting?", ["Red, yellow, blue", "Red, green, blue", "Cyan, magenta, yellow", "Black, white, grey"], 0, "easy",
         "Painters traditionally mix from red, yellow and blue."),
        ("Which school, founded by Walter Gropius, shaped modern design?", ["De Stijl", "Bauhaus", "Art Nouveau", "Dada"], 1, "medium",
         "The Bauhaus was founded in Weimar in 1919."),
        ("Who designed the Guggenheim Museum in Bilbao?", ["Frank Gehry", "Zaha Hadid", "Le Corbusier", "Renzo Piano"], 0, "medium",
         "Frank Gehry designed it, opened in 1997."),
        ("Which architect called a house a machine for living in?", ["Mies van der Rohe", "Le Corbusier", "Frank Lloyd Wright", "Louis Sullivan"], 1, "hard",
         "Le Corbusier said it in his book Towards an Architecture."),
        ("Which art movement is Piet Mondrian most associated with?", ["Cubism", "Surrealism", "De Stijl", "Impressionism"], 2, "hard",
         "Mondrian was a leading figure of De Stijl."),
    ]),
    ("Pop Culture & Cinema", "Films, music and television.", "Pop Culture", [
        ("Which film features the line May the Force be with you?", ["Star Trek", "Star Wars", "Avatar", "Dune"], 1, "easy",
         "It is a famous line from Star Wars."),
        ("Which streaming service produced Stranger Things?", ["Netflix", "Hulu", "Disney+", "HBO"], 0, "easy",
         "Stranger Things is a Netflix original."),
        ("Who directed the film Inception?", ["Steven Spielberg", "Christopher Nolan", "James Cameron", "Ridley Scott"], 1, "medium",
         "Christopher Nolan directed Inception in 2010."),
        ("Which band released the album Abbey Road?", ["The Rolling Stones", "Pink Floyd", "The Beatles", "Queen"], 2, "medium",
         "Abbey Road was released by The Beatles in 1969."),
        ("Which film won the first Academy Award for Outstanding Picture?", ["Wings", "Sunrise", "Metropolis", "The Jazz Singer"], 0, "hard",
         "Wings won at the first ceremony in 1929."),
        ("Who composed the score for the film Interstellar?", ["John Williams", "Hans Zimmer", "Ennio Morricone", "Howard Shore"], 1, "hard",
         "Hans Zimmer composed the Interstellar score."),
    ]),
]


def run():
    Base.metadata.create_all(bind=engine)
    added = 0
    with SessionLocal() as db:
        for name, desc, tag, items in DATA:
            cat = db.scalar(select(Category).where(Category.name == name))
            if not cat:
                cat = Category(name=name, description=desc, group_tag=tag)
                db.add(cat)
                db.flush()
            existing = set(db.scalars(select(Question.text).where(Question.category_id == cat.id)))
            for text, options, correct, diff, expl in items:
                if text not in existing:
                    db.add(Question(category_id=cat.id, text=text, options=options,
                                    correct_index=correct, difficulty=diff, explanation=expl))
                    added += 1
        db.commit()
    print(f"Added {added} new questions")


if __name__ == "__main__":
    run()