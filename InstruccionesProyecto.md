#objetivo:

1. Vamos a crear un proyecto web basico usando Flask en python que tendra la capacidad de devolver la solucion a la ecuacion f(x) = 0, donde f(x) es un polinomio que como maximo sera de grado 2; para tal fin se debe hacer uso de matematica simbolica con alguna libreria de  y numpy.

2. La aplicacion debe tener pruebas unitarias con pytest.

3. La aplicacion debe estar debidamente documantada con Swagger.

4. Se debe Contenerizar la aplicación usando Docker, con un archivo Dockerfile que:
-  Utiliza una imagen base oficial de Python de la version 3.12.
-  Instala las dependencias necesarias desde un archivo requirements.txt.
-  Debe tener el respectivo archivo dockerignore. 
-  Se debe exponer el puerto 5000 para la aplicación Flask.
-  Configura el comando necesario para ejecutar la aplicación Flask.

5. La aplicacion debe tener un archivo readme.md que contenga todos la descripcion detallada del proyecto y un paso a paso de como configrarlo, inicializarlo y lanzar la aplicacion.

6. La aplicacion tendra la capacidad de guardar los ejercicios que se logran desarrollar en base de datos de posgres, para tal fin se debe adicionar al archivo readme.md los pasos necessarios para la creacion de la db usando una imagen de docker.
6. La aplicacion debera tener un archivo de docker-compose.yml que tenga  necesario para desplegar la aplicacion teniendo en cuenta que hara uso  tanto de una imagen creada basado  en el archivo dockerfile (aplicativo) como de una imagen para postgres la cual cargara los settings de conexion y configuracion desde el archivo .env

7. la aplicacion debe tener un endpint llamada healt donde debe validar la corercta conexion a la base de datos devolviendo un mensaje 'base de datos ok' en caso de que todo este corriendo adecuadamente, en caso contrario se debe manejar el mensaje de excepcion teniendo en cuenta que no haya falas de seguridad.

8. el archivo .env tendra ademas de los campos necesarios para la conexion y confiuracion de la base de datos, el campo INLOCAL el cual tendra el valor de 'entregable5'.

9. la aplicacion ebe trener una apariencia en tonos verdes y dee usar Jinja y boostrap para tener una interfaz intuitiva.

10. Debe existir una capeta templates dodne se almacenen todos los archivos .html que sirven como base para el aplicativo.

11. La aplicacion debe validar cuando arranca si las tablas estan debidamente creadas, si no existen crearlas de forma automatica.

12. adicionalmente existora un archivo settingsDB.json que tendra la misma informacion de conexion que el archivo .env a excepcion del campo INLOCAL, la idea es que al iniciar el aplicativo se lea con os de python las llaves del entorno virtual validando el la existencia del campo INLOCAL y que tenga el valor entregable5 y se cargaran los parametros para la base de datos; en caso de que no se encuentre el campo INLOCAL se cargaran los settings de DB del archivo settingsDB.json

#	Generación de Schemas con Pydantic:
- usuariosSchema.
- ejerciciosSchemas.

# Generación de modelos SQLAlchemy:
usuarioSchema:
•	id (primary key).
•	usuario (nombre de proyecto).
•   fechaVisita (fecha y hora de la ultima visita realizada a la pagina)


ejerciciosSchemas
•	id (primary key).
•	id_usuaro (llave para reacionar el ejercicio con el usuario).
•   x1    (primera solucion)
•   x2    (segunda solucion)
•	description (mensaje).



# Generación de endpoints mvc:
En este aso los datos se manejaran en formato json en todos los endpoints

-  **Get** :cuando se acceda a la raiz(/) se devolverá un HTML index.html el cual mostrara un mensaje de bienvenida donde estara un cuadro de texto para ingresar el usuario y un boton de 'iniciar'.

Al dar click en iniciar se debe procesar por el backend el campo de usuario, almacenarlo en la tabla 'usuarios', en caso de que se envie vacio el parametro, el valor por defecto sera 'anonimo' y redireccionara a GET/solver/{nombre}

-  **GET/solver/{nombre}** : se devolverá un HTML, el cual tendra: 
    un cuadro de texto donde se colocara la ecuacion que se debe resolver:
    Ejemplo: 2x = 1

    un boton 'resolver' que llamara al endpoint POST/find

    un div que mostrara en formato latex el resultado

    un listado de los ejercicios que ya haya resuelto asociados al usuario actual.

- **POST/find**: este endpoint es el encargado de solucionar la acuacion f(x) = 0
El backend debe estar en la capacidad de filtrar correctamente la estructura de la ecuacion que se busca resolver basado en los siguienets criterios

  a) El baclend debe buscar en base de datos si el ejercicios ya ha sido resuelto y devolverlo, en caso contrario se hara uso de la libreria de matemnatica sinmbolica para la solucion de la ecuacion 
  b) resolver ax^2 + bx + c = 0 y mostrar las dos soluciones incluyendo si son numeros complejos
     En caso de que se ingrese x*x se interpretara x^2. Nora: a,b y c son valores cualquiera
     Tambien debe repornarse que tipo de soluciones son.
     Ejemplo x^2 + 1 = 0 devolveria  x1 = -i y x2 = i y el mensaje sera 'solucion de dos raices imaginarias'. y se almacenara en la tabla 'ejercicios'
  c) en caso de que a = 0 sea se devolvera solo una solucion
     Ejemplo x + 1 = 0 devolvera x1 = -1 y el mensaje sera  'solucion unica' y se almacenara en la tabla 'ejercicios'

  d) En caso de que se tenga tanto a = 0 como b = a no se almacenara en base de datos y se mostrara el  mensaje 'ecuacion inconsistente'.

  e) en caso de que se detecte que es una ecuacion de orden mayor a 2 no se resuelve, no se guarda en base de datos y se muestracel mensaje 'ecuacion fuera de alcance'
  









