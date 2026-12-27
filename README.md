# Fitness Core - Proyecto Final Python

Aplicación web hecha con Django para gestionar actividades físicas, rutinas, calendario, amigos y chat

## Tecnologías
- Python 3
- Django
- PostgreSQL (Neon)
- HTML y CSS
- Git
- python-dotenv
- Vercel

## Cómo ejecutarlo en local

1. Clonar el repositorio:
   "git clone https://github.com/christianPC16/App_Fitness.git"

2. Entrar en la carpeta:
   "cd App_Fitness"

3. Crear y activar el entorno virtual:
   "python -m venv env"
   ".\env\Scripts\activate" (Windows)

4. Instalar dependencias:
   "pip install -r requirements.txt"

5. Crear un archivo ".env" en la raíz con:
    DATABASE_URL=...
    DJANGO_SECRET_KEY=...
    DEBUG=True

6. Aplicar migraciones:
    "python manage.py migrate"

7. Crear superusuario (opcional):
    "python manage.py createsuperuser"

8. Arrancar:
    "python manage.py runserver"

9. Entrar a "http://127.0.0.1:8000/" o al admin en "/admin/"

## Funcionalidades
- Registro y login de usuarios
- Catálogo de actividades creado desde el admin
- Registro de entrenamientos con datos específicos (peso, repeticiones, tiempo, distancia...)
- Calendario que marca los días entrenados
- Historial para editar o borrar registros
- Perfil con foto en Base64
- Amigos con solicitudes y chat
- Notificaciones

## Estructura
- "fitness_core/": configuración del proyecto
- "web/": app principal (modelos, vistas, plantillas, estáticos)

## Notas
- Las credenciales van en ".env" (no se sube a Git)
- Los logs se guardan en "logs/app.log" en local y por consola en Vercel