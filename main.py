import csv
import json
import os
import locale
from datetime import datetime, timedelta
from collections import Counter, defaultdict

#configurar idioma a español 
locale.setlocale(locale.LC_TIME, "es_ES.UTF-8")

#variables 
datos_entrenamiento = []        #lista principal 
dias_entrenamiento_lista = []    #(para el Punto 3 y 6)
fechas_obj_lista = []            #(para el Punto 4)

#1 y 2: lectura y dia de la semana
with open('actividad_2.csv', newline='', encoding='utf-8') as pincha:
    estudion = csv.DictReader(pincha)#reader
    
    for fila in estudion:
        
        #guarada formato fecha
        fecha_obj = datetime.strptime(fila['timestamp'], '%Y-%m-%d %H:%M')
        
        #dia de la semana
        dia_entrenamientos = fecha_obj.strftime('%A')
        
        
        fila['fecha_obj'] = fecha_obj
        fila['dia_semana'] = dia_entrenamientos
        
     
        datos_entrenamiento.append(fila)
        dias_entrenamiento_lista.append(dia_entrenamientos)
        fechas_obj_lista.append(fecha_obj)
        
        print(dia_entrenamientos) 



#punto 3: indicar cual es el/los día/s de la semana que tienen mas sesiones
print("\n3. dia/s con mas sesiones de entrenamiento:")

contar_dias = Counter(dias_entrenamiento_lista)

conteo_maximo = contar_dias.most_common(1)[0][1] 

dias_mas_sesiones = [
    dia for dia, conteo in contar_dias.items() if conteo == conteo_maximo
]

print(f"   conteo maximo de dias entrenados: {conteo_maximo}")
print(f"   dia/s con mas sesiones: {', '.join(dias_mas_sesiones)}")


#punto 4: cuantos dias pasaron entre el primer y ultimo entrenamiento 
print("\n4. dias transcurridos entre el primer y ultimo entrenamiento: ")

# ordenamos la lista de objetos de fecha 
fechas_obj_lista.sort() 
fecha_inicio = fechas_obj_lista[0]
fecha_fin = fechas_obj_lista[-1]

diferencia = fecha_fin.date() - fecha_inicio.date() 
dias_transcurridos = diferencia.days

print(f"   primer entrenamiento: {fecha_inicio.strftime('%Y-%m-%d')}")
print(f"   ultimo entrenamiento: {fecha_fin.strftime('%Y-%m-%d')}")
print(f"   dias transcurridos: {dias_transcurridos} dias.")


#punto 5: mostrar el campeon que mas entreno 
print("\n5. campeon que mas entreno: ")

#contador con todos los nombres de los campeones
contador_campeones = Counter(registro['campeon'] for registro in datos_entrenamiento)
campeon_max = contador_campeones.most_common(1)[0] # (nombre, cantidad)

print(f"   el campeon que mas entreno es {campeon_max[0]} con {campeon_max[1]} sesiones.")


#punto 6: promedio de entrenamientos por cada dia de la semana
print("\n6. promedio de entrenamientos por cada dia de la semana ")

# contamos cuantos dias unicos hubo para cada dia de la semana 
dias_unicos_entrenamiento = set(r['fecha_obj'].date() for r in datos_entrenamiento)
conteo_dias_unicos = Counter(d.strftime('%A') for d in dias_unicos_entrenamiento)

print("   dia de la semana | promedio de sesiones")

for dia, total_sesiones in contar_dias.items():
    veces_aparece = conteo_dias_unicos.get(dia, 0)
    if veces_aparece > 0:
        promedio = total_sesiones / veces_aparece
        print(f"   {dia:<15} | {promedio:.2f}")


#punto7: campeon que mas entrena los fines de semana (sabado y domingo)
print("\n7. campeon que mas entrena los fines de semana ")

FINES_DE_SEMANA = ['sábado', 'domingo']

#filtramos los datos usando una funcion lambda para quedarnos solo con el fin de semana
entrenamientos_finde = list(filter(lambda r: r['dia_semana'] in FINES_DE_SEMANA, datos_entrenamiento))

#contamos las sesiones de fin de semana por campeon
conteo_finde = Counter(r['campeon'] for r in entrenamientos_finde)

if conteo_finde:
    campeon_finde_max = conteo_finde.most_common(1)[0]
    print(f"   el campeon que mas entreno en fin de semana es {campeon_finde_max[0]} con {campeon_finde_max[1]} sesiones.")
else:
    print("   no hay registros de entrenamiento en fin de semana.")


#punto 8 y 9: generar archivos de salida 

print("\n8 y 9. archivos de salida:")

CARPETA_SALIDA = 'salida'
os.makedirs(CARPETA_SALIDA, exist_ok=True)
print(f"carpeta '{CARPETA_SALIDA}/' creada.")


#punto 8: crear archivo .csv con campeones y cantidad 
ARCHIVO_CSV_SALIDA = os.path.join(CARPETA_SALIDA, 'entrenamientos_por_campeon.csv')
#usamos el conteo_campeones generado en el punto 5
 
with open(ARCHIVO_CSV_SALIDA, mode='w', newline='', encoding='utf-8') as file:
    writer = csv.DictWriter(file, fieldnames=['campeon', 'cantidad'])
    writer.writeheader()
    
    for campeon, cantidad in contador_campeones.items():
        writer.writerow({'campeon': campeon, 'cantidad': cantidad})

print(f"archivo CSV creado: {ARCHIVO_CSV_SALIDA}")


# punto 9: generar archivo .json con resumen por día ---
ARCHIVO_JSON_SALIDA = os.path.join(CARPETA_SALIDA, 'resumen_entrenamiento.json')

# Creamos una estructura: {dia: {campeon: cantidad}}
campeones_por_dia = defaultdict(lambda: defaultdict(int)) 

for registro in datos_entrenamiento:
    dia = registro['dia_semana']
    campeon = registro['campeon']
    campeones_por_dia[dia][campeon] += 1

# estructura final para JSON
datos_json = {
    'total_registros': len(datos_entrenamiento),
    'campeones_por_dia': {
        dia: dict(campeones) for dia, campeones in campeones_por_dia.items()
    }
}

with open(ARCHIVO_JSON_SALIDA, mode='w', encoding='utf-8') as file:
    # usamos ensure_ascii=False para que los caracteres en español se vean bien en el JSON
    json.dump(datos_json, file, indent=4, ensure_ascii=False) 

print(f"archivo JSON creado: {ARCHIVO_JSON_SALIDA}")
