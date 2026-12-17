"""Tudo o que e texto seu fica aqui. Mude, rode gen_assets.py e pronto."""

USER = "Jopako"
NAME = ("João Paulo", "Kowalski")
ROLES = "Computer Science Student  /  Software Developer"
# O lema em codigo: pares (trecho, cor)
MOTTO = [("while", "#F79A35"), (" (", "#A9BDCF"), ("true", "#FFBF1F"), (") { ", "#A9BDCF"), ("learn", "#8FD0DE"),
         ("(); ", "#A9BDCF"), ("build", "#8FD0DE"), ("(); }", "#A9BDCF")]

ABOUT = ("I enjoy turning ideas into applications and exploring new technologies "
         "through hands-on projects.")
FACTS = [
    ("Studying", "Computer Science"),
    ("Focus", "Software development and web applications"),
    ("Improving", "Java, C#, JavaScript and web development"),
    ("Method", "Learning by building projects and solving problems"),
]

STACK = [
    ("Languages & frameworks", ["Java", "C#", "JavaScript", "React", "Node.js", "Spring"]),
    ("Databases", ["PostgreSQL", "MongoDB", "SQLite", "MySQL"]),
    ("Tools", ["Git", "GitHub", "Docker", "Linux", "Windows", "VS Code"]),
]

# Projetos, na ordem em que aparecem: (repositorio, titulo no card, descricao).
# Para trocar um, mude a linha. Lista vazia = usa os repositorios fixados no perfil.
PROJECTS = [
    ("Perceptron-em-Astros-Luminosos", "Perceptron for Stars",
     "A hand-written perceptron that tells star candidates from noise in 7x7 pixel crops of astronomy photos."),
    ("Altas", "Altas",
     "Turns static floor plans into interactive maps, so people can find their way around a campus. Team project."),
    ("Aupostomato", "Aupostomato",
     "A browser roguelike that mixes poker and deck building, with a pushdown automaton driving the gameplay."),
    ("Bikes", "Bikes API",
     "REST API for a bike rental shop: customers, bikes and rentals, with JWT authentication and Swagger docs."),
    ("GAPI", "GAPI",
     "Project plan for a web platform to manage the official ordinances of IFC Videira. Team project."),
    ("Sompur", "Sompur",
     "A desktop MP3 player where every song gets the cover, title and artist you choose. Built with Electron."),
]
MAX_PROJECTS = 6

# Linguagens que nao devem entrar no grafico
IGNORED_LANGS = {"HTML", "CSS", "SCSS", "Dockerfile", "Shell", "Batchfile", "Makefile", "PowerShell"}
