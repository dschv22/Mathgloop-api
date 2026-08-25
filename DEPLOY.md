# 🚀 Guía de Despliegue en Producción (Host / Cloud)

Esta guía explica paso a paso cómo subir y desplegar **MathGloop API** en cualquier plataforma de hosting en la nube o servidor VPS.

---

## 📋 Resumen de Opciones de Hosting

| Plataforma | Tipo | Dificultad | Costo | Recomendado para |
| :--- | :--- | :--- | :--- | :--- |
| **[Render.com](https://render.com/)** | PaaS (Nube) | ⭐ Muy Fácil | Plan Gratuito disponible | Deploy rápido con GitHub (Recomendado) |
| **[Railway.app](https://railway.app/)** | PaaS (Nube) | ⭐ Muy Fácil | Créditos de inicio | Apps móviles y Webhooks |
| **[Koyeb](https://www.koyeb.com/)** | PaaS (Nube) | ⭐ Muy Fácil | Plan Gratuito | Microservicios Docker |
| **VPS (DigitalOcean / Linode / AWS)** | Servidor Linux | ⭐⭐⭐ Media | $4 - $6 / mes | Control total, SQLite persistente y alto tráfico |
| **Docker** | Contenedor | ⭐⭐ Fácil | N/A | Cualquier host con soporte Docker |

---

## 🌟 Opción 1: Despliegue en Render.com (Recomendada y Automática)

Gracias al archivo [`render.yaml`](file:///c:/Users/DSCH-V/Desktop/Mathgloop-api/render.yaml) incluido en el proyecto, Render puede configurar todo de forma automática.

1. **Sube tu proyecto a GitHub**:
   ```bash
   git init
   git add .
   git commit -m "Deploy MathGloop API"
   git branch -M main
   git remote add origin https://github.com/TU_USUARIO/Mathgloop-api.git
   git push -u origin main
   ```

2. **Crea una cuenta en [Render.com](https://render.com/)** e inicia sesión con GitHub.
3. Haz clic en **"New +"** $\rightarrow$ **"Web Service"** (o **"Blueprint"**).
4. Conecta tu repositorio de GitHub `Mathgloop-api`.
5. Si lo configuras manualmente:
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. En **Environment Variables**, añade:
   - `JWT_SECRET_KEY` = `una_clave_secreta_larga_y_segura`
   - `GEMINI_API_KEY` = `tu_clave_de_gemini` *(Opcional para activar IA Avanzada)*
   - `GEMINI_MODEL` = `gemini-2.5-flash` *(Opcional)*
7. Haz clic en **"Create Web Service"**.
8. ¡Listo! Render te dará una URL pública tipo: `https://mathgloop-api.onrender.com`.

---

## 🌟 Opción 2: Despliegue en Railway.app

1. Entra a [Railway.app](https://railway.app/) e inicia sesión con GitHub.
2. Haz clic en **"New Project"** $\rightarrow$ **"Deploy from GitHub repo"**.
3. Selecciona `Mathgloop-api` (Railway usará [`railway.json`](file:///c:/Users/DSCH-V/Desktop/Mathgloop-api/railway.json) y [`Procfile`](file:///c:/Users/DSCH-V/Desktop/Mathgloop-api/Procfile) automáticamente).
4. En **Variables**, agrega `JWT_SECRET_KEY` y `OPENAI_API_KEY`.
5. En **Settings** $\rightarrow$ **Networking**, haz clic en **"Generate Domain"** para obtener tu URL pública HTTPS.

---

## 🐳 Opción 3: Despliegue con Docker y Docker Compose

Si tienes un servidor VPS o cualquier máquina con Docker instalado:

1. **Iniciar el contenedor**:
   ```bash
   docker-compose up -d --build
   ```
2. **Ver logs**:
   ```bash
   docker-compose logs -f
   ```
3. **Detener el servicio**:
   ```bash
   docker-compose down
   ```
> La base de datos SQLite se guardará en el volumen `mathgloop-db-data` garantizando que los usuarios y el historial no se pierdan al reiniciar el contenedor.

---

## 🖥️ Opción 4: Despliegue en Servidor VPS Linux (Ubuntu 22.04 / 24.04)

### 1. Conéctate a tu servidor e instala dependencias
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv nginx git curl
```

### 2. Clona el repositorio
```bash
cd /var/www
sudo git clone https://github.com/TU_USUARIO/Mathgloop-api.git
cd Mathgloop-api
sudo chown -R $USER:$USER /var/www/Mathgloop-api
```

### 3. Crea el entorno virtual e instala los paquetes
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configura el servicio Systemd para auto-arranque
Crea el archivo de servicio:
```bash
sudo nano /etc/systemd/system/mathgloop.service
```
Pega el siguiente contenido:
```ini
[Unit]
Description=MathGloop FastAPI Application Server
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/Mathgloop-api
Environment="PATH=/var/www/Mathgloop-api/.venv/bin"
Environment="JWT_SECRET_KEY=clave_secreta_super_segura_2026"
ExecStart=/var/www/Mathgloop-api/.venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
```

Inicia y habilita el servicio:
```bash
sudo systemctl daemon-reload
sudo systemctl start mathgloop
sudo systemctl enable mathgloop
```

### 5. Configura Nginx como Reverse Proxy y SSL Gratis con Certbot
Edita la configuración de Nginx:
```bash
sudo nano /etc/nginx/sites-available/mathgloop
```
Agrega:
```nginx
server {
    server_name api.tudominio.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```
Activa el sitio y reinicia Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/mathgloop /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

Instala SSL gratuito (HTTPS):
```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d api.tudominio.com
```

---

## 📲 Configuración en tu App Android

Una vez que tengas tu URL de producción (por ejemplo `https://mathgloop-api.onrender.com` o `https://api.tudominio.com`):

1. **Base URL de la API**:
   ```java
   public static final String BASE_URL = "https://mathgloop-api.onrender.com/api/v1/";
   ```
2. **URL del WebView de Login**:
   ```java
   webView.loadUrl("https://mathgloop-api.onrender.com/login");
   ```
