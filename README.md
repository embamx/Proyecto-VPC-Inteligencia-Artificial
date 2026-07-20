# Sistema de Asistencia Automatizada con Reconocimiento Facial

Proyecto que utiliza la librería [DeepFace](https://github.com/serengil/deepface) para
reconocer rostros y registrar automáticamente la asistencia de personas (estudiantes,
empleados, etc.) en un archivo CSV.

## ¿Qué hace este proyecto?

1. Guarda fotos de referencia de cada persona en `known_faces/<nombre>/`.
2. Recibe una imagen (una foto individual, varias fotos en una carpeta, o una foto
   tomada con la cámara) que simula la "captura" de la cámara del salón/oficina.
3. Usa DeepFace para comparar el rostro detectado contra la base de rostros conocidos.
4. Si encuentra una coincidencia, registra la asistencia (nombre, fecha, hora) en
   `attendance.csv`, evitando registrar a la misma persona dos veces el mismo día.

## Estructura del proyecto

```
attendance-facial-recognition/
├── attendance.py        # Script principal
├── requirements.txt
├── known_faces/          # Base de datos de rostros conocidos
│   └── <nombre_persona>/
│       └── foto1.jpg
├── captures/              # Imágenes de prueba que simulan capturas de cámara
└── attendance.csv         # Se genera automáticamente al correr el proyecto
```

## Instalación

1. Crea y activa un entorno virtual:

```bash
python3 -m venv venv
source venv/bin/activate      # En Windows: venv\Scripts\activate
```

2. Instala las dependencias:

```bash
pip install -r requirements.txt
```

## Preparar la base de rostros conocidos

Dentro de `known_faces/`, crea una carpeta por cada persona con al menos una foto
de su rostro (de frente, buena iluminación). Ejemplo:

```
known_faces/
├── juan_perez/
│   └── foto1.jpg
└── maria_lopez/
    └── foto1.jpg
```

## Cómo correr el proyecto

### Opción A: Procesar una sola imagen

```bash
python attendance.py --image ruta/a/la/foto.jpg
```

### Opción B: Procesar varias imágenes (simulando varias capturas de cámara)

Coloca una o más fotos de prueba dentro de la carpeta `captures/` y corre:

```bash
python attendance.py --captures
```

### Opción C: Tomar una foto en vivo con la cámara de la computadora

```bash
python attendance.py --webcam
```

Esto toma una foto con la cámara, la guarda en `captures/` y la procesa
inmediatamente.

## Resultado

Cada vez que se reconoce a una persona, se agrega una fila a `attendance.csv` con
las columnas: `nombre`, `fecha`, `hora`. Si la persona ya registró asistencia ese
día, no se vuelve a registrar.

## Notas

- Si el rostro en la imagen no coincide con nadie en `known_faces/`, no se
  registra asistencia y se muestra un mensaje en consola.
- La primera vez que se corre el proyecto, DeepFace descargará automáticamente
  los pesos del modelo de reconocimiento facial (requiere conexión a internet).
- Este proyecto cumple únicamente con el mínimo indispensable solicitado:
  detección y reconocimiento facial en tiempo real/simulado, y registro
  automático de asistencia en un archivo.
