# AHT Agrology – Legend Description Update
**Automatic generation of map-legend descriptions from attribute codes (ArcGIS Pro / Python)**
**Generación automática de descripciones de leyenda a partir de códigos de atributos (ArcGIS Pro / Python)**

---

## English

### Overview
In a land-survey geodatabase, each *Homogeneous Land Area* polygon stores its properties (land class, climate, slope shape, erosion, flooding, drainage, etc.) as coded values. To publish a map, every polygon also needs a readable legend description in the "observations" field.

Writing those descriptions by hand for thousands of polygons is slow and inconsistent. This ArcGIS Pro script tool reads each polygon's coded attributes, translates them with the geodatabase domains, and writes a complete legend sentence into the `Observacio` field.

### How it works
1. The coded-value domains of the geodatabase are read and stored in a dictionary.
2. The tool iterates over the feature class with an `UpdateCursor`, inside an edit session.
3. For each polygon it goes through the attribute fields between `CLASE` and `UClimatica`, and from `FPendiente` onwards, skipping empty values (`0`, empty text, `None`).
4. Each coded value is translated into its domain description, and the text is assembled in a fixed structure ("Tierras de clase …, relieve …, con clima …, presentan …, corresponden a …, y valor potencial …").
5. Special classes (urban zone, water bodies, collector and receiving valleys, artificial territories) receive a fixed description instead.
6. The final text is written into `Observacio`, and the elapsed time is reported.

### Repository structure
```
├── src/
│   └── Actualizar_leyenda_ArcGIS_Pro.py   # ArcGIS Pro script tool
├── requirements.txt
├── .gitignore
└── README.md
```

### Requirements and usage
- ArcGIS Pro (provides `arcpy`).
- A file geodatabase containing the feature class to update, with the fields `CLASE`, `UClimatica`, `FPendiente` and `Observacio`, and the coded-value domains referenced in the script (for example `CLASE DE TIERRAS VALOR POTENCIAL`, `FORMAS DE LA PENDIENTE`, `SUBCLASE POR CLIMA`).
- Add `src/Actualizar_leyenda_ArcGIS_Pro.py` as a script tool in a toolbox with two parameters: (0) geodatabase, (1) feature class (must be inside that geodatabase).
- The feature class must **not** be open in another edit session while the tool runs.
- Output: the `Observacio` field is filled for every record of the input feature class (the data is modified in place).

### Data availability
The geodatabases are **not included**: they are restricted-use and/or very large. The expected inputs are described above and by the field and domain names that appear in the script.

### Notes
- Developed for the Agrology Subdirectorate workflow.
- Companion tool: AHT Agrology Field Automation, which fills the attribute fields from the map-unit symbol.
- Author: **Juan José Toro Yepes** · juantoro31296@gmail.com

---

## Español

### Descripción general
En una geodatabase de levantamiento de tierras, cada polígono de *Área Homogénea de Tierra* guarda sus propiedades (clase de tierra, clima, forma de la pendiente, erosión, inundación, drenaje, etc.) como valores codificados. Para publicar un mapa, cada polígono necesita además una descripción de leyenda legible en el campo de observaciones.

Escribir esas descripciones a mano para miles de polígonos es lento y poco consistente. Esta herramienta de script de ArcGIS Pro lee los atributos codificados de cada polígono, los traduce con los dominios de la geodatabase y escribe una frase de leyenda completa en el campo `Observacio`.

### Cómo funciona
1. Se leen los dominios de valores codificados de la geodatabase y se guardan en un diccionario.
2. La herramienta recorre la clase de entidad con un `UpdateCursor`, dentro de una sesión de edición.
3. Para cada polígono revisa los campos entre `CLASE` y `UClimatica`, y desde `FPendiente` en adelante, omitiendo los valores vacíos (`0`, texto vacío, `None`).
4. Cada valor codificado se traduce a la descripción de su dominio y el texto se arma con una estructura fija ("Tierras de clase …, relieve …, con clima …, presentan …, corresponden a …, y valor potencial …").
5. Las clases especiales (zona urbana, cuerpos de agua, vallecitos colector y receptor, territorios artificializados) reciben una descripción fija.
6. El texto final se escribe en `Observacio` y se informa el tiempo de ejecución.

### Estructura del repositorio
```
├── src/
│   └── Actualizar_leyenda_ArcGIS_Pro.py   # herramienta de script de ArcGIS Pro
├── requirements.txt
├── .gitignore
└── README.md
```

### Requisitos y uso
- ArcGIS Pro (incluye `arcpy`).
- Una GDB de archivos con la clase de entidad a actualizar, con los campos `CLASE`, `UClimatica`, `FPendiente` y `Observacio`, y los dominios de valores codificados que el script menciona (por ejemplo `CLASE DE TIERRAS VALOR POTENCIAL`, `FORMAS DE LA PENDIENTE`, `SUBCLASE POR CLIMA`).
- Agregar `src/Actualizar_leyenda_ArcGIS_Pro.py` como herramienta de script en una toolbox con dos parámetros: (0) geodatabase, (1) clase de entidad (debe estar dentro de esa GDB).
- La clase de entidad **no** debe estar en edición en otra sesión mientras corre la herramienta.
- Resultado: el campo `Observacio` queda diligenciado en todos los registros de la clase de entidad de entrada (los datos se modifican directamente).

### Disponibilidad de datos
Las geodatabases **no se incluyen**: son de uso restringido y/o muy pesadas. Las entradas esperadas están descritas arriba y en los nombres de campos y dominios que aparecen en el script.

### Notas
- Desarrollada para el flujo de trabajo de la Subdirección de Agrología.
- Herramienta complementaria: AHT Agrology Field Automation, que diligencia los campos de atributos a partir del símbolo de la unidad.
- Autor: **Juan José Toro Yepes** · juantoro31296@gmail.com
