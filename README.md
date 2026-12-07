CleanLead AI
Descripcion del proyecto
CleanLead AI es una aplicacion web pensada para empresas de limpieza residencial en Estados Unidos que tienen entre 2 y 10 trabajadores. Su objetivo es ayudar a identificar los clientes potenciales con mayor probabilidad de contratar un servicio.

El modelo fue preparado con datos sinteticos que simulan situaciones del sector. Todavia no se ha validado con clientes reales.
Tecnologias utilizadas
- Python y FastAPI
- HTML, CSS y JavaScript
- SQLite
- Scikit-learn y MLflow
- Docker y Docker Compose
- Pytest y GitHub Actions
Como ejecutar el proyecto
1. Instalar Docker Desktop y abrirlo.
2. Descargar el repositorio y abrir la carpeta en Visual Studio Code.
3. Abrir una terminal y ejecutar:
docker compose up --build
Esperar a que termine el entrenamiento del modelo y se inicie la aplicacion.
- Aplicacion: http://localhost:8000
- MLflow: http://localhost:5000
- Documentacion de la API: http://localhost:8000/docs
Para comprobar la separacion de datos, crear dos cuentas y revisar las predicciones y el historial de cada una.

Para detener el sistema, presionar Ctrl+C y ejecutar:
docker compose down
Este comando conserva los datos. Para eliminar tambien los volumenes se puede usar docker compose down -v, teniendo en cuenta que se perderan los datos almacenados.
Pruebas
Para ejecutar las pruebas automatizadas:
docker compose run --rm --no-deps app pytest -q
GitHub Actions ejecuta las pruebas con cada push y pull request. La proteccion de la rama principal se debe configurar manualmente para exigir que las pruebas pasen.

Las pruebas de aislamiento utilizan un modelo simulado. La carga del modelo real desde MLflow se debe comprobar por separado.
Planes y usuarios
Cada usuario tiene su propia cuenta, historial y limite de predicciones segun el plan seleccionado. SQLite permite controlar el consumo mediante transacciones y consultar los datos de cada cuenta por separado.

Los planes son de demostracion y no incluyen cobros reales.
Monitoreo
La ruta /monitor permite consultar el PSI diario del valor de las cotizaciones frente a los datos de entrenamiento sinteticos y la exactitud del modelo cuando se registran resultados reales.

Se necesitan al menos 100 observaciones para interpretar el PSI. La exactitud no esta disponible hasta registrar los resultados de los clientes.

Los objetivos del sistema son:
- 99% de predicciones validas procesadas correctamente al mes.
- 70% de exactitud mensual con al menos 100 clientes potenciales etiquetados. Este objetivo es provisional.
El monitoreo HTTP externo no esta instalado y las alertas estan documentadas en el PDF, pero no automatizadas.
Publicacion
La carpeta landing contiene la pagina comercial en ingles y se puede publicar en Vercel o GitHub Pages como sitio estatico. La demostracion ilustrativa se debe reemplazar por una grabacion real del sistema funcionando.

La aplicacion y MLflow estan pensados para ejecutarse localmente. Antes de publicarlos se necesita configurar HTTPS, secretos, limites de solicitudes y otras medidas de seguridad.
Evidencias pendientes de comprobar
- Inicio del sistema con Docker.
- Metricas y version del modelo en MLflow.
- Separacion de datos entre dos cuentas.
- Ejecucion exitosa y fallida de GitHub Actions. La prueba fallida se puede realizar en una rama separada y luego corregirla.
- Publicacion de la pagina y grabacion del video.
El proyecto es un prototipo y no se ha comprobado su impacto comercial en empresas reales.