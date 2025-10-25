# MCP Client Python

Cliente MCP (Model Context Protocol) desarrollado en Python que integra una API backend con FastAPI y un frontend interactivo con Streamlit. Este proyecto permite conectarse a servidores MCP y ejecutar herramientas a través de una interfaz web intuitiva.

## 📋 Descripción

MCP Client Python es una aplicación completa que facilita la interacción con servidores MCP. Proporciona:

- **Backend API**: API REST construida con FastAPI para gestionar conexiones MCP y ejecutar herramientas
- **Frontend Interactivo**: Interfaz de chat construida con Streamlit para interactuar con el cliente MCP
- **Gestión de Conversaciones**: Almacenamiento y recuperación de historiales de conversaciones
- **Soporte Multi-herramientas**: Capacidad de conectarse a múltiples servidores MCP y utilizar sus herramientas

## 🏗️ Estructura del Proyecto

```
mcp-client-py/
├── api/                          # Backend FastAPI
│   ├── main.py                   # Punto de entrada de la API
│   ├── mcp_client.py             # Cliente MCP principal
│   ├── conversations/            # Gestión de conversaciones
│   ├── utils/                    # Utilidades (logger, etc.)
│   └── .env                      # Variables de entorno (API keys)
├── front/                        # Frontend Streamlit
│   ├── main.py                   # Punto de entrada de Streamlit
│   ├── chatbot.py                # Lógica del chatbot
│   └── utils/                    # Utilidades del frontend
├── pyproject.toml                # Configuración del proyecto y dependencias
├── uv.lock                       # Lock file de dependencias
└── README.md                     # Este archivo
```

## 🔧 Dependencias

El proyecto utiliza las siguientes dependencias principales:

- **anthropic** (>=0.71.0): SDK de Anthropic para interactuar con Claude
- **fastapi** (>=0.119.1): Framework web para el backend
- **streamlit** (>=1.50.0): Framework para el frontend interactivo
- **mcp** (>=1.18.0): Protocolo Model Context Protocol
- **fastmcp** (>=2.12.4): Herramientas FastMCP
- **python-dotenv** (>=1.1.1): Gestión de variables de entorno
- **httpx** (>=0.28.1): Cliente HTTP asincrónico
- **beautifulsoup4** (>=4.14.2): Parsing de HTML

## 📦 Gestor de Paquetes

Este proyecto utiliza **uv** como gestor de paquetes, que es más rápido y eficiente que pip. Asegúrate de tener uv instalado en tu sistema.

### Instalar uv

```bash
# En Windows (usando pip)
pip install uv

# O descargar desde https://github.com/astral-sh/uv
```

## ⚙️ Configuración

### Variables de Entorno

El proyecto requiere un archivo `.env` en la carpeta `api/` para almacenar las API keys necesarias:

```bash
# api/.env
ANTHROPIC_API_KEY=tu_api_key_aqui
```

**Importante**: Nunca commits el archivo `.env` a tu repositorio. Está incluido en `.gitignore`.

## 🚀 Instalación y Ejecución

### 1. Clonar el Repositorio

```bash
git clone https://github.com/tu-usuario/mcp-client-py.git
cd mcp-client-py
```

### 2. Instalar Dependencias

```bash
# Usando uv (recomendado)
uv sync

# O usando pip
pip install -e .
```

### 3. Configurar Variables de Entorno

Crea un archivo `.env` en la carpeta `api/`:

```bash
# api/.env
ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxx
```

### 4. Ejecutar la API Backend

```bash
# Desde la raíz del proyecto
uvicorn api.main:app --reload
```

La API estará disponible en `http://localhost:8000`

Documentación interactiva: `http://localhost:8000/docs`

### 5. Ejecutar el Frontend Streamlit (en otra terminal)

```bash
# Desde la raíz del proyecto
streamlit run front/main.py
```

El frontend estará disponible en `http://localhost:8501`

## 📡 Funcionamiento

### Flujo de Ejecución

1. **Usuario interactúa con Streamlit**: El usuario escribe un mensaje en la interfaz de Streamlit
2. **Envío a API**: El frontend envía el mensaje a la API backend mediante HTTP
3. **Procesamiento MCP**: La API procesa el mensaje utilizando el cliente MCP
4. **Ejecución de Herramientas**: Si es necesario, se ejecutan herramientas del servidor MCP
5. **Respuesta**: La API retorna la respuesta al frontend
6. **Visualización**: Streamlit muestra la respuesta al usuario

### Componentes Principales

#### Backend (api/mcp_client.py)

- **MCPClient**: Clase principal que gestiona la conexión con servidores MCP
- Métodos clave:
  - `connect_to_server()`: Conecta a un servidor MCP
  - `call_tool()`: Ejecuta una herramienta del servidor
  - `chat()`: Procesa mensajes y genera respuestas

#### Frontend (front/chatbot.py)

- **Chatbot**: Clase que gestiona la interfaz de usuario
- Métodos clave:
  - `display_message()`: Muestra mensajes en la interfaz
  - `send_message()`: Envía mensajes a la API
  - Manejo de herramientas y resultados

#### API (api/main.py)

- Endpoints FastAPI para:
  - Conectar a servidores MCP
  - Enviar mensajes
  - Recuperar historiales de conversaciones
  - Ejecutar herramientas

## 🔌 Endpoints de la API

### Conectar a Servidor MCP

```
POST /connect
Body: {
  "server_script_path": "/ruta/al/servidor-mcp.py"
}
```

### Enviar Mensaje

```
POST /chat
Body: {
  "message": "Tu mensaje aquí",
  "conversation_id": "id_conversacion_opcional"
}
```

### Obtener Historial

```
GET /conversations/{conversation_id}
```

## 📝 Ejemplo de Uso

1. Inicia la API:
```bash
uvicorn api.main:app --reload
```

2. En otra terminal, inicia Streamlit:
```bash
streamlit run front/main.py
```

3. Abre `http://localhost:8501` en tu navegador

4. Conecta a un servidor MCP proporcionando la ruta del script

5. Comienza a interactuar escribiendo mensajes

## 🛠️ Desarrollo

### Estructura de Archivos de Configuración

- `pyproject.toml`: Define el nombre, versión, dependencias y configuración del proyecto
- `uv.lock`: Archivo de lock que asegura versiones consistentes de dependencias
- `.python-version`: Especifica la versión de Python requerida (>=3.11)

### Agregar Nuevas Dependencias

```bash
# Agregar una nueva dependencia
uv add nombre_paquete

# Agregar una dependencia de desarrollo
uv add --dev nombre_paquete
```

## 📚 Recursos Útiles

- [Documentación de MCP](https://modelcontextprotocol.io/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [uv Package Manager](https://github.com/astral-sh/uv)

## 📄 Licencia

Este proyecto está bajo licencia MIT.

## 👤 Autor

Desarrollado como cliente MCP en Python.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor, abre un issue o pull request para sugerencias y mejoras.
