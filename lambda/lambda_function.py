import json
import boto3
from botocore.exceptions import ClientError
from datetime import timedelta, datetime, timezone


timestream_query = boto3.client('timestream-query')

local_hours = -5
local_tz = timezone(timedelta(hours=local_hours))

def convert_utc_to_local(ts_str):
    
    ts_clean = ts_str.split('.')[0]  # "2025-11-24 17:56:47"
    dt_utc = datetime.strptime(ts_clean, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    dt_local = dt_utc.astimezone(local_tz)

    return dt_local.strftime("%Y-%m-%d %H:%M:%S")

def lambda_handler(event, context):
    try:    


        # obtener parámetros 
        query_params = event.get('queryStringParameters', {})
        device_id = query_params.get('device_id') if query_params else None
        limit = query_params.get('limit', '100') if query_params else '100'
        
        # Query para obtener todos los datos
        query = f"""
            SELECT 
                device_id,
                time as timestamp,
                measure_name,
                CAST("measure_value"::bigint AS double) AS value
            FROM sensor_values_db."values_sensors_esp32"
            WHERE measure_name IN ('humidity', 'temperature')
            {f"AND device_id = '{device_id}'" if device_id else ""}
            ORDER BY time DESC, device_id
            LIMIT {limit}
        """
        
        response = timestream_query.query(QueryString=query)
        
        # Procesar resultados y agrupar por timestamp y device_id
        readings = {}
        
        for row in response['Rows']:
            dev_id = row['Data'][0]['ScalarValue']
            ts_utc = row['Data'][1]['ScalarValue']
            measure_name = row['Data'][2]['ScalarValue']
            value = float(row['Data'][3]['ScalarValue'])

            # convertir a hora local
            ts_local = convert_utc_to_local(ts_utc)
            
            # Crear clave única por device_id y timestamp
            key = f"{dev_id}_{ts_local}"
            
            if key not in readings:
                readings[key] = {
                    'device_id': dev_id,
                    'timestamp': ts_local,
                    'temperature': None,
                    'humidity': None
                }
            
            # Asignar el valor según el tipo de medida
            if measure_name == 'temperature':
                readings[key]['temperature'] = value
            elif measure_name == 'humidity':
                readings[key]['humidity'] = value
        
        # Convertir a lista
        result = list(readings.values())
        
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
                
            },
            'body': json.dumps({
                'count': len(result),
                'data': result
            }, indent=2)
        }
        
    except ClientError as e:
        print(f"Error de Timestream: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Error al consultar Timestream',
                'message': str(e)
            })
        }
    except Exception as e:
        print(f"Error general: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': 'Error interno del servidor',
                'message': str(e)
            })
        }