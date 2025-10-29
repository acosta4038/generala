
# Generala (Tkinter, OOP) - con extras

- Animación al lanzar dados (sin dependencias externas).
- Sonido al lanzar (usa `root.bell()`, compatible multiplataforma).
- Guardar y cargar partida a `partida_generala.json`.
- Soporta 1 a 4 jugadores (los adicionales son CPU simple).

## Requisitos
- Python 3.9+
- Tkinter (viene incluido en la mayoría de distribuciones).

## Ejecución
```bash
python main.py
```

## Estructura
```
generala/
├── main.py
├── models/
│   ├── __init__.py
│   ├── dado.py
│   ├── generala_game.py
│   └── jugador.py
└── ui/
    ├── __init__.py
    └── generala_gui.py
```
