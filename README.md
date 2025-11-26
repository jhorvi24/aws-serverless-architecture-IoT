# 🌡️ AWS Serverless IoT Architecture - Monitoreo de Sensores

> Arquitectura serverless completa para monitoreo de temperatura y humedad con ESP32, AWS IoT Core, Timestream y dashboard web en tiempo real.

![AWS](https://img.shields.io/badge/AWS-IoT_Core-FF9900?style=for-the-badge&logo=amazon-aws)
![Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?style=for-the-badge&logo=aws-lambda)
![Timestream](https://img.shields.io/badge/AWS-Timestream-FF9900?style=for-the-badge&logo=amazon-aws)
![ESP32](https://img.shields.io/badge/ESP32-IoT-000000?style=for-the-badge&logo=espressif)

---

## 📋 Tabla de Contenidos

- [Descripción General](#-descripción-general)
- [Arquitectura](#-arquitectura)
- [Componentes](#-componentes)
- [Configuración Paso a Paso](#-configuración-paso-a-paso)
- [Estructura del Proyecto](#-estructura-del-proyecto)
- [Uso](#-uso)
- [Troubleshooting](#-troubleshooting)

---

## 🎯 Descripción General

Este proyecto implementa una solución IoT completa y escalable utilizando servicios serverless de AWS. Un dispositivo ESP32 equipado con sensor DHT11 envía datos de temperatura y humedad a la nube, donde son procesados, almacenados y visualizados en tiempo real a través de un dashboard web moderno.

### ✨ Características Principales

- 📡 **Comunicación MQTT segura** con AWS IoT Core
- 💾 **Almacenamiento optimizado** en Amazon Timestream (base de datos de series temporales)
- ⚡ **API REST serverless** con Lambda y API Gateway
- 📊 **Dashboard interactivo** con gráficos en tiempo real
- 🔄 **Auto-refresh** cada 30 segundos
- 📥 **Exportación de datos** a CSV
- 🌐 **Hosting estático** en Amazon S3
- 🔒 **Seguridad** con certificados X.509

---

## 🏗️ Arquitectura

```
┌─────────────┐
│   ESP32     │ ──── Sensor DHT11 (Temperatura/Humedad)
│  + DHT11    │
└──────┬──────┘
       │ MQTT (TLS 1.2)
       │ Puerto 8883
       ▼
┌─────────────────────┐
│   AWS IoT Core      │ ──── Certificados X.509
│   (MQTT Broker)     │
└──────┬──────────────┘
       │
       │ IoT Rule
       ▼
┌─────────────────────┐
│  Amazon Timestream  │ ──── Base de datos de series temporales
│  (Time Series DB)   │
└─────────────────────┘
       ▲
       │ Query
       │
┌──────┴──────────────┐
│   AWS Lambda        │ ──── Función Python 3.x
│   (Query Handler)   │
└──────┬──────────────┘
       │
       │ Trigger
       ▼
┌─────────────────────┐
│   API Gateway       │ ──── REST API (GET /datasensors)
│   (REST API)        │
└──────┬──────────────┘
       │ HTTPS
       │
       ▼
┌─────────────────────┐
│   Amazon S3         │ ──── Hosting estático
│   (Static Website)  │
└─────────────────────┘
       │
       ▼
┌─────────────────────┐
│   Dashboard Web     │ ──── HTML + CSS + JavaScript
│   (Frontend)        │
└─────────────────────┘
```

---

## 🧩 Componentes

### 1. 🔌 Hardware - ESP32
- **Microcontrolador**: ESP32 DevKit
- **Sensor**: DHT11 (temperatura y humedad)
- **Conectividad**: WiFi + MQTT
- **LED**: Indicador visual (GPIO 2)

### 2. ☁️ AWS IoT Core
- **Protocolo**: MQTT sobre TLS
- **Puerto**: 8883
- **Autenticación**: Certificados X.509
- **Topic**: `esp32-01/data`

### 3. 💾 Amazon Timestream
- **Base de datos**: `sensor_values_db`
- **Tabla**: `values_sensors_esp32`
- **Retención**: Configurable

### 4. ⚡ AWS Lambda
- **Runtime**: Python 3.x
- **Función**: Consultar Timestream y retornar JSON
- **Conversión**: UTC a hora local (GMT-5)

### 5. 🌐 API Gateway
- **Tipo**: REST API
- **Método**: GET
- **Endpoint**: `/datasensors`
- **CORS**: Habilitado

### 6. 🗂️ Amazon S3
- **Tipo**: Static Website Hosting
- **Contenido**: Dashboard HTML/CSS/JS

---

## 🚀 Configuración Paso a Paso

### 📍 Paso 1: Configurar AWS IoT Core

#### 1.1 Crear una Thing (Dispositivo)

1. Ve a **AWS IoT Core** → **Manage** → **Things**
2. Click en **Create things**
3. Selecciona **Create single thing**
4. Nombre: `ESP32_Sensor_01`
5. Click **Next**

#### 1.2 Generar Certificados

1. Selecciona **Auto-generate a new certificate**
2. **Descarga** los siguientes archivos:
   - 📄 Device certificate (`xxx-certificate.pem.crt`)
   - 🔑 Private key (`xxx-private.pem.key`)
   - 📋 Root CA certificate (Amazon Root CA 1)
3. Click **Activate** y luego **Attach a policy**

#### 1.3 Crear y Adjuntar Política

1. Ve a **Security** → **Policies** → **Create policy**
2. Nombre: `ESP32_IoT_Policy`
3. Agrega los siguientes permisos:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "iot:Connect",
        "iot:Publish",
        "iot:Subscribe",
        "iot:Receive"
      ],
      "Resource": "*"
    }
  ]
}
```

4. Adjunta la política al certificado creado

#### 1.4 Obtener el Endpoint

1. Ve a **Settings** en AWS IoT Core
2. Copia el **Device data endpoint** (ejemplo: `xxxxx.iot.us-east-1.amazonaws.com`)

---

### 📍 Paso 2: Configurar Amazon Timestream

#### 2.1 Crear Base de Datos

1. Ve a **Amazon Timestream** → **Databases**
2. Click **Create database**
3. Configuración:
   - Nombre: `sensor_values_db`
   - Tipo: **Standard database**
4. Click **Create database**

#### 2.2 Crear Tabla

1. Dentro de la base de datos, click **Create table**
2. Configuración:
   - Nombre: `values_sensors_esp32`
   - Memory store retention: `1 day` (ajustar según necesidad)
   - Magnetic store retention: `30 days` (ajustar según necesidad)
3. Click **Create table**

---

### 📍 Paso 3: Configurar Regla de IoT Core

#### 3.1 Crear Regla para Timestream

1. Ve a **AWS IoT Core** → **Message routing** → **Rules**
2. Click **Create rule**
3. Configuración:
   - Nombre: `ESP32_to_Timestream`
   - SQL statement:

```sql
SELECT 
  device_id,
  temperature,
  humidity,
  timestamp() as time
FROM 'esp32-01/data'
```

4. En **Actions**, selecciona **Timestream**
5. Configuración de la acción:
   - Database: `sensor_values_db`
   - Table: `values_sensors_esp32`
   - Dimensions:
     - Name: `device_id` | Value: `${device_id}`
   - Timestamp: `${time}`
   - Timestamp unit: `MILLISECONDS`

6. Crea o selecciona un **IAM Role** con permisos para escribir en Timestream

#### 3.2 Permisos del IAM Role

El rol debe tener esta política:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "timestream:WriteRecords",
        "timestream:DescribeEndpoints"
      ],
      "Resource": "*"
    }
  ]
}
```

---

### 📍 Paso 4: Configurar AWS Lambda

#### 4.1 Crear Función Lambda

1. Ve a **AWS Lambda** → **Functions** → **Create function**
2. Configuración:
   - Nombre: `QueryTimestreamSensors`
   - Runtime: **Python 3.12**
   - Architecture: **x86_64**
3. Click **Create function**

#### 4.2 Agregar Código

Copia el contenido del archivo `lambda/lambda_function.py` en el editor de Lambda.

#### 4.3 Configurar Permisos

1. Ve a **Configuration** → **Permissions**
2. Click en el **Execution role**
3. Agrega la política `AmazonTimestreamReadOnlyAccess` o crea una personalizada:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "timestream:DescribeEndpoints",
        "timestream:Select"
      ],
      "Resource": "*"
    }
  ]
}
```

#### 4.4 Configurar Timeout

1. Ve a **Configuration** → **General configuration**
2. Aumenta el **Timeout** a `30 segundos`

---

### 📍 Paso 5: Configurar API Gateway

#### 5.1 Crear API REST

1. Ve a **API Gateway** → **Create API**
2. Selecciona **REST API** (no private)
3. Configuración:
   - Protocol: **REST**
   - Nombre: `IoT-Sensors-API`
   - Endpoint Type: **Regional**

#### 5.2 Crear Recurso y Método

1. Click **Create resource**
   - Resource name: `datasensors`
   - Resource path: `/datasensors`

2. Selecciona el recurso `/datasensors` → **Create method**
   - Method type: **GET**
   - Integration type: **Lambda Function**
   - Lambda function: `QueryTimestreamSensors`
   - Click **Create method**

#### 5.3 Habilitar CORS

1. Selecciona el recurso `/datasensors`
2. Click **Enable CORS**
3. Configuración:
   - Access-Control-Allow-Origin: `*`
   - Access-Control-Allow-Headers: `Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token`
   - Access-Control-Allow-Methods: `GET,OPTIONS`
4. Click **Save**

#### 5.4 Desplegar API

1. Click **Deploy API**
2. Stage: **New stage**
3. Stage name: `prod` o `datasensors`
4. Click **Deploy**
5. **Copia la URL** del Invoke URL (ejemplo: `https://xxxxx.execute-api.us-east-1.amazonaws.com/datasensors`)

---

### 📍 Paso 6: Configurar ESP32

#### 6.1 Instalar Librerías en Arduino IDE

Instala las siguientes librerías desde el Library Manager:

- `DHT sensor library` by Adafruit
- `Adafruit Unified Sensor`
- `PubSubClient` by Nick O'Leary
- `ArduinoJson` by Benoit Blanchon

#### 6.2 Configurar Credenciales

Edita el archivo `ESP32/credentials.h`:

```cpp
// WiFi
const char* ssid = "TU_WIFI_SSID";
const char* password = "TU_WIFI_PASSWORD";

// AWS IoT Core
const char* AWS_IoT_Endpoint = "xxxxx.iot.us-east-1.amazonaws.com";
const char* THINGSNAME = "ESP32_Sensor_01";

// Certificados (contenido de los archivos descargados)
const char AWS_CERT_CA[] PROGMEM = R"EOF(
-----BEGIN CERTIFICATE-----
[Contenido del Root CA]
-----END CERTIFICATE-----
)EOF";

const char AWS_CERT_CRT[] PROGMEM = R"EOF(
-----BEGIN CERTIFICATE-----
[Contenido del Device Certificate]
-----END CERTIFICATE-----
)EOF";

const char AWS_CERT_PRIVATE[] PROGMEM = R"EOF(
-----BEGIN RSA PRIVATE KEY-----
[Contenido del Private Key]
-----END RSA PRIVATE KEY-----
)EOF";
```

#### 6.3 Conexiones del Hardware

```
ESP32          DHT11
-----          -----
GPIO 5    →    DATA
3.3V      →    VCC
GND       →    GND

GPIO 2    →    LED (opcional)
```

#### 6.4 Cargar el Código

1. Abre `ESP32/aws_esp32.ino` en Arduino IDE
2. Selecciona la placa: **ESP32 Dev Module**
3. Selecciona el puerto COM correcto
4. Click **Upload**

---

### 📍 Paso 7: Configurar Dashboard en S3

#### 7.1 Crear Bucket S3

1. Ve a **Amazon S3** → **Create bucket**
2. Configuración:
   - Bucket name: `iot-dashboard-sensors` (debe ser único globalmente)
   - Region: `us-east-1` (o la misma región de tu API)
   - **Desmarcar** "Block all public access"
   - Confirmar que entiendes que el bucket será público
3. Click **Create bucket**

#### 7.2 Habilitar Static Website Hosting

1. Selecciona el bucket creado
2. Ve a **Properties** → **Static website hosting**
3. Click **Edit**
4. Configuración:
   - Static website hosting: **Enable**
   - Hosting type: **Host a static website**
   - Index document: `index.html`
5. Click **Save changes**
6. **Copia la URL** del website endpoint

#### 7.3 Configurar Política del Bucket

1. Ve a **Permissions** → **Bucket policy**
2. Click **Edit** y pega:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::iot-dashboard-sensors/*"
    }
  ]
}
```

3. Reemplaza `iot-dashboard-sensors` con el nombre de tu bucket
4. Click **Save changes**

#### 7.4 Configurar el Dashboard

Edita `dashboard-IoT/config.js`:

```javascript
const APP_CONFIG = {
    apiBaseUrl: "https://xxxxx.execute-api.us-east-1.amazonaws.com",
    defaultDeviceId: "esp32_01",
    pageLimit: 100,
    autoRefresh: {
        enabled: true,
        intervalSeconds: 30
    }
};
```

Reemplaza la URL con tu endpoint de API Gateway.

#### 7.5 Subir Archivos al Bucket

**Opción A: Usando AWS CLI**

```bash
cd dashboard-IoT
aws s3 sync . s3://iot-dashboard-sensors --exclude ".git/*" --exclude "README.md"
```

**Opción B: Usando la Consola**

1. Ve al bucket en S3
2. Click **Upload**
3. Arrastra todos los archivos de la carpeta `dashboard-IoT`:
   - `index.html`
   - `styles.css`
   - `config.js`
   - `api.js`
   - `ui.js`
   - `chart.js`
   - `main.js`
4. Click **Upload**

---

## 📁 Estructura del Proyecto

```
aws-serverless-architecture-IoT/
│
├── 📂 ESP32/
│   ├── aws_esp32.ino          # Código principal del ESP32
│   └── credentials.h          # Credenciales WiFi y AWS (NO SUBIR A GIT)
│
├── 📂 lambda/
│   └── lambda_function.py     # Función Lambda para consultar Timestream
│
├── 📂 dashboard-IoT/
│   ├── index.html             # Estructura del dashboard
│   ├── styles.css             # Estilos (tema oscuro)
│   ├── config.js              # Configuración de API
│   ├── api.js                 # Cliente API
│   ├── ui.js                  # Gestión de interfaz
│   ├── chart.js               # Renderizado de gráficos
│   ├── main.js                # Controlador principal
│   └── README.md              # Documentación del dashboard
│
└── README.md                  # Este archivo
```

---

## 🎮 Uso

### Iniciar el Sistema

1. **Conecta el ESP32** a la alimentación
2. El dispositivo se conectará automáticamente a WiFi y AWS IoT Core
3. Comenzará a enviar datos cada **10 segundos**
4. Los datos se almacenan en **Timestream**
5. Accede al **dashboard** mediante la URL de S3

### Monitorear en Tiempo Real

1. Abre el dashboard en tu navegador
2. Verás:
   - 📊 **Gráficos** de temperatura y humedad
   - 📋 **Tabla** con los últimos 10 registros
   - 🔄 **Auto-refresh** cada 30 segundos
   - 📥 **Botón de exportación** a CSV

### Parámetros de la API

**Obtener todos los datos:**
```
GET https://xxxxx.execute-api.us-east-1.amazonaws.com/datasensors
```

**Filtrar por dispositivo:**
```
GET https://xxxxx.execute-api.us-east-1.amazonaws.com/datasensors?device_id=esp32_01
```

**Limitar resultados:**
```
GET https://xxxxx.execute-api.us-east-1.amazonaws.com/datasensors?limit=50
```

### Formato de Respuesta

```json
{
  "count": 100,
  "data": [
    {
      "device_id": "esp32_01",
      "timestamp": "2025-11-26 14:30:45",
      "temperature": 27.0,
      "humidity": 65.0
    }
  ]
}
```

---

## 🔧 Troubleshooting

### ❌ ESP32 no se conecta a WiFi

**Síntomas:** El ESP32 muestra puntos infinitos en el Serial Monitor

**Soluciones:**
- ✅ Verifica el SSID y contraseña en `credentials.h`
- ✅ Asegúrate de que la red sea 2.4GHz (ESP32 no soporta 5GHz)
- ✅ Verifica que el router esté encendido y en rango

### ❌ ESP32 no se conecta a AWS IoT Core

**Síntomas:** "AWS IoT Timeout!" en el Serial Monitor

**Soluciones:**
- ✅ Verifica que el endpoint de IoT Core sea correcto
- ✅ Confirma que los certificados estén correctamente copiados
- ✅ Asegúrate de que el certificado esté **activado** en AWS
- ✅ Verifica que la política IoT tenga los permisos correctos
- ✅ Confirma que la política esté adjunta al certificado

### ❌ Los datos no llegan a Timestream

**Síntomas:** No hay datos en la tabla de Timestream

**Soluciones:**
- ✅ Ve a **IoT Core** → **Test** → **MQTT test client**
- ✅ Suscríbete al topic `esp32-01/data` para ver si llegan mensajes
- ✅ Verifica que la regla de IoT esté **habilitada**
- ✅ Revisa los logs de CloudWatch de la regla
- ✅ Confirma que el IAM Role tenga permisos de escritura en Timestream

### ❌ Lambda retorna error 500

**Síntomas:** El dashboard muestra "Error al cargar datos"

**Soluciones:**
- ✅ Ve a **CloudWatch** → **Log groups** → `/aws/lambda/QueryTimestreamSensors`
- ✅ Revisa los logs para ver el error específico
- ✅ Verifica que el IAM Role tenga permisos de lectura en Timestream
- ✅ Confirma que el nombre de la base de datos y tabla sean correctos
- ✅ Aumenta el timeout de Lambda si es necesario

### ❌ Dashboard no muestra datos (Error CORS)

**Síntomas:** Error en la consola del navegador: "CORS policy blocked"

**Soluciones:**
- ✅ Verifica que CORS esté habilitado en API Gateway
- ✅ Confirma que Lambda retorne los headers CORS:
  ```python
  'Access-Control-Allow-Origin': '*'
  ```
- ✅ Despliega nuevamente la API después de cambios
- ✅ Limpia la caché del navegador (Ctrl + Shift + R)

### ❌ Dashboard no carga (Error 403)

**Síntomas:** "Access Denied" al acceder al dashboard

**Soluciones:**
- ✅ Verifica que el bucket S3 tenga la política pública configurada
- ✅ Confirma que "Block all public access" esté desactivado
- ✅ Asegúrate de que Static Website Hosting esté habilitado
- ✅ Usa la URL del website endpoint, no la URL del bucket

### ❌ Timestamps incorrectos

**Síntomas:** Las fechas/horas no coinciden con tu zona horaria

**Soluciones:**
- ✅ Edita `lambda_function.py` y ajusta:
  ```python
  local_hours = -5  # Cambia según tu zona horaria
  ```
- ✅ Verifica que el ESP32 tenga configurado NTP:
  ```cpp
  configTime(-5*3600, 0, "pool.ntp.org");
  ```

---

## 💰 Costos Estimados


- ✅ **IoT Core**: Más de 5 mil millones de mensajes 0.7 USD por millón de mensajes
- ✅ **Lambda**: 0.2 USD por millón de solicitudes
- ✅ **API Gateway**: 1 USD por 300 millones de solicitudes
- ✅ **S3**: 5GB almacenamiento + 0.0004 USD por 1000 solicitudes GET
- ✅ **Timestream**: 0.5 USD por 1 millón de escrituras de 1 KB

---

## 🎓 Conceptos Aprendidos

Este proyecto te permite aprender:

- ✅ Comunicación MQTT segura con TLS
- ✅ Arquitectura serverless en AWS
- ✅ Bases de datos de series temporales
- ✅ API REST con Lambda y API Gateway
- ✅ Hosting de sitios estáticos en S3
- ✅ Programación de microcontroladores ESP32
- ✅ Visualización de datos en tiempo real
- ✅ Manejo de certificados X.509
- ✅ Políticas IAM y seguridad en AWS

---

## 🚀 Mejoras Futuras

- [ ] 📱 Notificaciones push cuando temperatura > umbral
- [ ] 📊 Dashboard con múltiples dispositivos
- [ ] 🔐 Autenticación de usuarios (Cognito)
- [ ] 📈 Análisis predictivo con ML
- [ ] 🌍 Geolocalización de dispositivos
- [ ] 📧 Alertas por email (SNS + SES)
- [ ] 🔄 Control remoto de actuadores
- [ ] 📱 App móvil (React Native)
- [ ] 🐳 Despliegue con Docker
- [ ] ⚙️ CI/CD con GitHub Actions

---

## 📚 Recursos Adicionales

### Documentación Oficial

- 📖 [AWS IoT Core Developer Guide](https://docs.aws.amazon.com/iot/latest/developerguide/)
- 📖 [Amazon Timestream Documentation](https://docs.aws.amazon.com/timestream/)
- 📖 [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/latest/dg/)
- 📖 [ESP32 Documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)

### Tutoriales

- 🎥 [AWS IoT Core Getting Started](https://aws.amazon.com/iot-core/getting-started/)
- 🎥 [ESP32 with Arduino IDE](https://randomnerdtutorials.com/getting-started-with-esp32/)

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

---

<div align="center">

**⚡ Construido con tecnologías serverless de AWS ⚡**

![Made with Love](https://img.shields.io/badge/Made%20with-❤️-red?style=for-the-badge)
![IoT](https://img.shields.io/badge/IoT-Enabled-blue?style=for-the-badge)
![Serverless](https://img.shields.io/badge/100%25-Serverless-orange?style=for-the-badge)

</div>