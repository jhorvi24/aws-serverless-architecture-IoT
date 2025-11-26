# IoT Dashboard - Sensor Monitoring

Dashboard web estático para monitoreo en tiempo real de sensores IoT conectados a AWS Timestream.

## 🚀 Características

- **Monitoreo en tiempo real** - Actualización automática cada 30 segundos
- **Visualización de datos** - Gráficos interactivos de temperatura y humedad
- **Historial** - Tabla con los últimos 10 registros
- **Exportación CSV** - Descarga todos los datos cargados
- **Diseño oscuro** - Interfaz profesional y minimalista
- **Responsive** - Funciona en desktop, tablet y móvil

## 📡 Configuración de API

### Endpoint
```
https://ysiflr9y08.execute-api.us-east-1.amazonaws.com/datasensors
```

### Parámetros de consulta
- `device_id` (opcional) - ID del dispositivo a consultar
- `limit` (opcional) - Número de registros a retornar (default: 100)

### Formato de respuesta
```json
{
  "count": 50,
  "data": [
    {
      "device_id": "esp32_01",
      "timestamp": "2025-11-24 12:56:47",
      "temperature": 27.0,
      "humidity": 33.0
    }
  ]
}
```

## 🔧 Configuración

Edita el archivo `config.js` para personalizar:

```javascript
const APP_CONFIG = {
    // URL base de tu API Gateway
    apiBaseUrl: "https://ysiflr9y08.execute-api.us-east-1.amazonaws.com",
    
    // Dispositivo por defecto
    defaultDeviceId: "esp32_01",
    
    // Número de registros a cargar
    pageLimit: 100,
    
    // Auto-refresh
    autoRefresh: {
        enabled: true,
        intervalSeconds: 30,
        latestDataOnly: true,
        pauseOnError: true
    },
    
    // Dispositivos disponibles
    availableDevices: [
        "esp32_01",
        "esp32_02", 
        "esp32_03"
    ]
};
```

## 📦 Despliegue en S3

### 1. Crear bucket S3
```bash
aws s3 mb s3://mi-iot-dashboard
```

### 2. Habilitar hosting estático
```bash
aws s3 website s3://mi-iot-dashboard --index-document index.html
```

### 3. Subir archivos
```bash
aws s3 sync . s3://mi-iot-dashboard --exclude ".git/*" --exclude "README.md"
```

### 4. Configurar política del bucket
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::mi-iot-dashboard/*"
    }
  ]
}
```

### 5. Configurar CORS en API Gateway
Asegúrate de que tu API Gateway tenga CORS habilitado:
- Access-Control-Allow-Origin: *
- Access-Control-Allow-Methods: GET, OPTIONS
- Access-Control-Allow-Headers: Content-Type

## 📁 Estructura de archivos

```
.
├── index.html          # Estructura HTML principal
├── styles.css          # Estilos (tema oscuro)
├── config.js           # Configuración (EDITAR AQUÍ)
├── api.js              # Cliente API
├── ui.js               # Gestión de interfaz
├── chart.js            # Renderizado de gráficos
├── main.js             # Controlador principal
└── README.md           # Este archivo
```

## 🎨 Personalización

### Cambiar colores
Edita las variables CSS en `styles.css`:
```css
:root {
    --accent-primary: #00d4ff;
    --temp-color: #ff6b6b;
    --humidity-color: #4ecdc4;
}
```

### Cambiar intervalo de auto-refresh
Edita `config.js`:
```javascript
autoRefresh: {
    intervalSeconds: 60  // Cambiar a 60 segundos
}
```

### Agregar más dispositivos
Edita `config.js`:
```javascript
availableDevices: [
    "esp32_01",
    "esp32_02",
    "esp32_03",
    "esp32_04"  // Agregar nuevo dispositivo
]
```

## 🔍 Solución de problemas

### El dashboard no muestra datos
1. Verifica que la URL de API en `config.js` sea correcta
2. Abre la consola del navegador (F12) para ver errores
3. Verifica que CORS esté habilitado en API Gateway
4. Confirma que el Lambda esté retornando datos correctamente

### Error de CORS
Asegúrate de que tu Lambda retorne los headers correctos:
```python
'headers': {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*'
}
```

### Los timestamps no se muestran correctamente
El Lambda ya convierte UTC a hora local (UTC-5). Si necesitas cambiar la zona horaria, edita el Lambda:
```python
local_hours = -5  # Cambiar según tu zona horaria
```

## 📊 Datos de ejemplo

El dashboard espera datos en este formato:
```json
{
  "count": 3,
  "data": [
    {
      "device_id": "esp32_01",
      "timestamp": "2025-11-24 16:50:37",
      "temperature": 26.0,
      "humidity": 34.0
    },
    {
      "device_id": "esp32_01",
      "timestamp": "2025-11-24 16:50:22",
      "temperature": 26.0,
      "humidity": 34.0
    }
  ]
}
```

## 🛠️ Tecnologías utilizadas

- **HTML5** - Estructura
- **CSS3** - Estilos (tema oscuro profesional)
- **JavaScript (Vanilla)** - Sin frameworks
- **Canvas API** - Gráficos nativos
- **Lucide Icons** - Iconografía
- **AWS S3** - Hosting estático
- **AWS API Gateway** - API REST
- **AWS Lambda** - Backend
- **AWS Timestream** - Base de datos de series temporales

## 📝 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 🤝 Soporte

Para problemas o preguntas, revisa:
1. La consola del navegador (F12)
2. Los logs de CloudWatch del Lambda
3. La configuración de CORS en API Gateway
4. Los permisos del bucket S3

## 🎯 Próximas mejoras

- [ ] Alertas configurables
- [ ] Múltiples tipos de sensores
- [ ] Comparación entre dispositivos
- [ ] Exportación a PDF
- [ ] Modo claro/oscuro toggle
- [ ] Filtros de fecha personalizados
