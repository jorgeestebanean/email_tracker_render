from fastapi.responses import RedirectResponse
import pytracking
from fastapi import FastAPI, Response
import pymysql
import os
import pymysql.cursors

app = FastAPI()


# Conexion BD

def conexionBD():
    try:
        host_db = os.getenv('MYSQLHOST')
        user_db = os.getenv('MYSQLUSER')
        pass_db = os.getenv('MYSQLPASSWORD')
        db_name = os.getenv('MYSQLDATABASE')
        port_env = os.getenv('MYSQLPORT')
        puerto = int(port_env)
       
        conexion = pymysql.connect(
            host=host_db,      
            user=user_db,     
            password=pass_db, 
            database=db_name, 
            port=puerto, 
            autocommit=True,
            cursorclass=pymysql.cursors.DictCursor
        )
        return conexion
    except Exception as e:
        print(f"Error real de conexión: {e}")
        return None


## ----------------------------------Trackeos-------------------------------------------------


#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
# Apertura gmail
#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
def insertarTrackApertura(conexion, email, campaña):
    try:
        cursor = conexion.cursor()
        sql = "INSERT INTO track_apertura (email, campaña, fecha) VALUES (%s, %s, NOW())"
        cursor.execute(sql, (email, campaña))
        conexion.commit()
    except pymysql.err.MySQLError as e:
        print(f"Error: al insertar en la base de datos: {e}")


@app.get("/track/apertura/{data}")
def track_open(data: str):
    result = pytracking.get_open_tracking_result(data)

    if not result:
        return Response(status_code=400)

    metadata = result.metadata or {}
    email_cliente = metadata.get("email")
    campaña = metadata.get("campaña")

    conexion = conexionBD()
    if not conexion:
        return Response(status_code=500)

    insertarTrackApertura(conexion, email_cliente, campaña)
    conexion.close()

    pixel_data, mime_type = pytracking.get_open_tracking_pixel()
    return Response(content=pixel_data, media_type=mime_type)

#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
#Trackeo boton registro 
#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------



def insertarTrackRegistro(conexion, email, campaña):
    try:
        cursor = conexion.cursor()
        sql = "INSERT INTO track_registro (email, campaña, fecha) VALUES (%s, %s, NOW())"
        cursor.execute(sql, (email, campaña))
        conexion.commit()
        cursor.close()  
    except pymysql.err.MySQLError as e:
        print(f"Error: al insertar en la base de datos: {e}")



@app.get("/track/registro/{data}")
def track_registro(data: str):
    result = pytracking.get_open_tracking_result(data)
    
    if not result:
        return Response(status_code=400)

    metadata = result.metadata or {}
    email_cliente = metadata.get("email")
    campaña = metadata.get("campaña")
    redireccion = metadata.get("redireccion")

    conexion = conexionBD()
    if not conexion:
        return Response(status_code=500)
    
    insertarTrackRegistro(conexion, email_cliente, campaña)
    conexion.close()

    return RedirectResponse(url=redireccion)
#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
#Trackeo prodcuto
#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------

def insertarTrackProducto(conexion, email, campaña, id_producto):
    try:
        cursor = conexion.cursor()
        sql = "INSERT INTO track_producto (email, campaña, id_producto, fecha) VALUES (%s, %s, %s, NOW())"
        cursor.execute(sql, (email, campaña, id_producto))
        conexion.commit()
        cursor.close()
    except pymysql.err.MySQLError as e:
        print(f"Error al insertar en la base de datos: {e}")

@app.get("/track/producto/{data}")
def track_producto(data: str):
    result = pytracking.get_open_tracking_result(data)

    if not result:
        return Response(status_code=400)

    metadata = result.metadata or {}
    email_cliente = metadata.get("email")
    campaña = metadata.get("campaña")
    id_producto = metadata.get("id_producto")
    redireccion = metadata.get("redireccion")

    conexion = conexionBD()
    if not conexion:
        return Response(status_code=500)

    insertarTrackProducto(conexion, email_cliente, campaña, id_producto)
    conexion.close()

    return RedirectResponse(url=redireccion)

#----------------------------------------------------------------------------------------------
#----------------------------------------------------------------------------------------------
