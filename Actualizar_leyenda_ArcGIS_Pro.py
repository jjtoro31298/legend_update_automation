#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# ---------------------------------------------------------------------------
# EN: ArcGIS Pro script tool. Fills the "Observacio" (observations) field of an
#     Homogeneous Land Area feature class with a legend description for each
#     polygon. The text is built from the attribute fields (class, climate,
#     slope shape, erosion, flooding, drainage, etc.) by looking up each coded
#     value in the geodatabase domains. Special classes (urban zone, water
#     bodies, valleys) receive a fixed description.
#     Parameters: (0) geodatabase, (1) feature class inside that geodatabase.
#     The feature class must not be open in another edit session.
#
# ES: Herramienta de script de ArcGIS Pro. Diligencia el campo "Observacio" de
#     una clase de entidad de Áreas Homogéneas de Tierra con la descripción de
#     la leyenda de cada polígono. El texto se construye a partir de los campos
#     de atributos (clase, clima, forma de pendiente, erosión, inundación,
#     drenaje, etc.) consultando cada valor codificado en los dominios de la
#     GDB. Las clases especiales (zona urbana, cuerpos de agua, vallecitos)
#     reciben una descripción fija.
#     Parámetros: (0) geodatabase, (1) clase de entidad dentro de esa GDB.
#     La clase de entidad no debe estar en edición en otra sesión.
# ---------------------------------------------------------------------------


import warnings
warnings.filterwarnings('ignore')

# Import arcpy module
import arcpy
import os
import re


import unicodedata
import time


# Script arguments
gdb_path = arcpy.GetParameterAsText(0)

feature_class_path = arcpy.GetParameterAsText(1)

arcpy.AddMessage(u"\n\nIniciando proceso de actualizacion de leyenda")

arcpy.env.workspace=gdb_path

start_time = time.time()

# Lista los campos del feature class
fields = [field.name for field in arcpy.ListFields(feature_class_path)]
fields_domains = [field.domain for field in arcpy.ListFields(feature_class_path)]


#Se guardan los dominios de la GDB en un dict
dominios = arcpy.da.ListDomains(gdb_path)

dic_dominios = {}
for domain in dominios:
	print('Domain name: ' + domain.name)
	if domain.domainType == "CodedValue":
		coded_values = domain.codedValues
		dic_dominios[domain.name] = coded_values
		
	elif domain.domainType == "Range":
		print('Min:', domain.range[0])
		print('Max:', domain.range[1])


clases_sin_data = ['CA', 'ZU']

#Se toman posiciones de algunos campos de interés
pos_clase = fields.index('CLASE')
pos_u_climatica = fields.index('UClimatica')
pos_f_pendiente = fields.index('FPendiente')
pos_obs = fields.index('Observacio')

fields_interes = list()
[fields_interes.append(campo) for campo in fields[pos_clase:pos_u_climatica+1]]
[fields_interes.append(campo) for campo in fields[pos_f_pendiente:]]


coma = ', '

values_error = [0, '', None] # Valores que no registran valor de los dominios

edit = arcpy.da.Editor(gdb_path)
edit.startEditing(False, True)  # El segundo parámetro True permite edición multiusuario

# Iniciar una sesión de edición
edit.startOperation()

with arcpy.da.UpdateCursor(feature_class_path, fields) as cursor:
	
	# Itera a través de las filas de la tabla de atributos
	contador_row = 0
	for row in cursor:
		# print(int(contador_row))
		contador_row += 1

		row_list = list(row)

		observacion = ''
		for pos_elemento, elemento_row in enumerate(row_list):
			
			if pos_elemento >= pos_clase and pos_elemento <pos_obs: 
				field_name = fields[pos_elemento]
				valor_row = elemento_row
				name_domain = fields_domains[pos_elemento]
				
				# print(field_name, valor_row)

				if field_name == 'CLASE':
					if valor_row == 14: #ZU
						observacion = 'Territorios artificializados' #'Zona urbana'
						continue
					elif valor_row == 16: #CA 
						observacion = 'Cuerpos de agua'
						continue
					elif valor_row == 15: #Q1
						observacion = 'Vallecito colector'
						continue
					elif valor_row == 17: #TA
						observacion = 'Territorios artificializados'
						continue
					elif valor_row == 18: #Q2
						observacion = 'Vallecito receptor'
						continue
					else: 
						inicio_obs = 'Tierras'
						observacion += inicio_obs + ' '
				
				# if valor_row !=0 and valor_row !='': # solo se agrega info a la obs si se tiene descripción del dato 
				if valor_row not in values_error:
					if field_name in fields_interes:
						# descripcion_dominio_final = unicodedata.normalize('NFKD', dic_dominios[name_domain][valor_row]).encode('ascii', 'ignore')
						descripcion_dominio_final =  dic_dominios[name_domain][valor_row]

						if '-' in descripcion_dominio_final:
							lista_palabras = descripcion_dominio_final.split('-',1)
							descripcion_dominio = lista_palabras[1].strip()
							if 'Con' in descripcion_dominio:
								nueva_descripcion = descripcion_dominio.replace('Con ', '')
								descripcion_dominio = nueva_descripcion # Se quita 'Con ' 
						else: descripcion_dominio = descripcion_dominio_final

						if name_domain == 'CLASE DE TIERRAS VALOR POTENCIAL':
							observacion += 'de clase ' + descripcion_dominio + coma
						elif name_domain == 'FORMAS DE LA PENDIENTE':
							descripcion_dominio = re.sub(r'\([^)]*\)', '', descripcion_dominio) # se quita lo que está en los paréntesis
							descripcion_dominio = descripcion_dominio.strip()
							observacion += 'relieve ' + descripcion_dominio + coma
						elif name_domain == 'SUBCLASE POR CLIMA':
							observacion += 'con clima ' + descripcion_dominio + coma
						elif name_domain == 'SUBCLASE POR VALOR POTENCIAL':
							observacion += 'y valor potencial ' + descripcion_dominio
						elif name_domain == 'SUBCLASE POR MISCELANEOS Y OTROS':
							observacion += 'corresponden a ' + descripcion_dominio + coma

						#Identificación erosión
						elif name_domain == 'SUBCLASE POR EROSION HIDRICA':
							descripcion_dominio = u'Erosión hídrica ' + descripcion_dominio
						elif name_domain == 'SUBCLASE POR EROSION EOLICA':
							descripcion_dominio = u'Erosión eólica ' + descripcion_dominio
						elif name_domain == 'SUBCLASE EROSION POR REMOCION EN MASA':
							descripcion_dominio = u'Erosión por remoción en masa ' + descripcion_dominio
						
						if pos_elemento > pos_f_pendiente and name_domain != 'SUBCLASE POR VALOR POTENCIAL' and name_domain != 'SUBCLASE POR MISCELANEOS Y OTROS':
							if 'presentan' in observacion: observacion += descripcion_dominio +  coma
							else: observacion += 'presentan ' + descripcion_dominio +  coma
				else:
					continue
		
		# observacion_encoded = observacion.encode('utf-8')
		row[pos_obs] = observacion
		

		cursor.updateRow(row)
		
edit.stopEditing(True)
end_time = time.time()

execution_time = end_time - start_time
horas_execution = execution_time/3600

# print('El tiempo de ejecución fue de ' + str(execution_time) + ' segundos o ' + str(horas_execution))

arcpy.AddMessage(u"\n\nFinalizado exitosamente!\n")
arcpy.AddMessage(u"\n\nEl tiempo de ejecucion fue de {0} segundos.\n".format(execution_time))

