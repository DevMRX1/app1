from config_token import *
import telebot
from telebot import types
from telebot.types import ForceReply
from telebot.types import InlineKeyboardMarkup
from telebot.types import InlineKeyboardButton
from telebot.types import InputMediaPhoto
import mysql.connector
import datetime
from datetime import datetime, timedelta, date
import re, os, json, requests, time

# Force the working directory to the script directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)

def resource_path(*parts):
    return os.path.join(BASE_DIR, *parts)

from bs4 import BeautifulSoup
import base64
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas

import sqlite3

# Tu configuración de Bot
bot = telebot.TeleBot("8643808545:AAGaociyooD27k6hp9iYjQ691pJwuZCPxYo")

# 🟢 AGREGA ESTA LÍNEA AQUÍ PARA CORREGIR EL ERROR:
mensajes_por_usuario = {}




@bot.message_handler(commands=["start"])
def cmd_start(message):
    hfirst_name = message.from_user.first_name
    
    # 1. Configuramos el teclado
    markup1 = InlineKeyboardMarkup(row_width=2)
    
    # 2. Definimos los botones de los Administradores
    url3 = InlineKeyboardButton("👑 DEV MRX", url="https://t.me/Dev_MRX00")
    url4 = InlineKeyboardButton("👑 LA CHAMA", url="https://t.me/LaChama_G5")
    url5 = InlineKeyboardButton("👑 ADRS", url="https://t.me/ADRS_Zafir")            
    url7 = InlineKeyboardButton("👑 HACHI DOX", url="https://t.me/hachidox")
    
    # 3. Definimos el botón del Grupo
    creditos1 = InlineKeyboardButton("☘️ Grupo Oficial ☘️", url="https://t.me/+1kxPWMqcyBpiMzhh")

    # 4. Agregamos PRIMERO los administradores (saldrán arriba)
    markup1.add(url3, url4, url5, url7) 
    
    # 5. Agregamos AL FINAL el botón del grupo en su propia fila
    markup1.row(creditos1)

    # Texto del mensaje
    caption_text = (
        f"<b>╔════  𝗕𝗜𝗘𝗡𝗩𝗘𝗡𝗜𝗗𝗢𝗦  ════╗</b>\n\n"
        f"<b>[ 𝗠𝗥𝗫 𝗗𝗔𝗧𝗔 ]</b>\n"
        f"<i>El bot que puede ver lo que otros ocultan.</i>\n\n"
        f"⚡ <b>𝗚𝗨Í𝗔 𝗥Á𝗣𝗜𝗗𝗔 𝗗𝗘 𝗖𝗢𝗠𝗔𝗡𝗗𝗢𝗦</b>\n"
        f"➥ /register  —  crea tu identidad digital\n"
        f"➥ /cmds      —  explora los comandos\n"
        f"➥ /me        —  revisa tu perfil y datos\n"
        f"➥ /buy      —  compra créditos\n\n"
        f"⚠️ <b>𝗔𝗩𝗜𝗦𝗢 𝗜𝗠𝗣𝗢𝗥𝗧𝗔𝗡𝗧𝗘</b> ⚠️\n"
        f"<i>La empresa no se hace responsable del mal uso que le den a la información.</i>\n\n"
        f"<b>𝗗𝗘𝗦𝗔𝗥𝗥𝗢𝗟𝗟𝗔𝗗𝗢 𝗣𝗢𝗥: </b> <a href='https://t.me/Dev_MRX00'>𝙈𝙍𝙓 | ʜʏᴘᴇʀ ᴠ ᴘᴇ</a>"
    )

    try:
        with open('FOTOS_INICIO/imagen_principal.jpg', 'rb') as principal_foto:
            bot.send_chat_action(message.chat.id, "upload_photo")
            bot.send_photo(
                message.chat.id,
                principal_foto,
                caption=caption_text,
                parse_mode="html",
                reply_markup=markup1
            )
    except FileNotFoundError:
        # Si la foto no existe, envía solo el texto para que el bot no se detenga
        bot.send_message(message.chat.id, caption_text, parse_mode="html", reply_markup=markup1)
        






















def conectar_mysql():
    conn = sqlite3.connect('pedata.db', check_same_thread=False)
    conn.isolation_level = None # Esto hace que los cambios se guarden solitos (autocommit)
    return conn


def determinar_plan_tiempo(plan_crd):
    if plan_crd == "STANDAR":
        plan_correc = "STANDAR"
        tiempo_minimo = 40

    elif plan_crd == "GOLD":
        tiempo_minimo = 30
        plan_correc = "GOLD"

    elif plan_crd == "HACKER":
        plan_correc = "HACKER"
        tiempo_minimo = 15
    else:
        plan_correc = "NO"
        tiempo_minimo = "NO"

    return plan_correc ,tiempo_minimo




def consulta_si_exite_el_id(user_id):
    try:
        # Conectamos a SQLite (pedata.db)
        conexion = conectar_mysql() 
        cursor = conexion.cursor()

        # CAMBIO 1: Usamos la tabla 'usuarios' (la que creó Node)
        # CAMBIO 2: Usamos '?' en lugar de '%s'
        consulta = "SELECT * FROM usuarios WHERE id = ?"
        cursor.execute(consulta, (user_id,))
        
        # Obtener el resultado
        resultado_consulta = cursor.fetchone()

        # Valores por defecto por si el usuario no existe
        defaults = [None] * 9
        defaults[2] = "BASICO"  # En la tabla de Node, el Plan es la columna 3 (índice 2)
        defaults[3] = 5         # Créditos por defecto
        defaults[4] = 90        # Anti-spam por defecto

        if not resultado_consulta:
            # Si no existe, devolvemos los valores por defecto
            resultado_final = list(defaults)
            resultado_final[0] = user_id
            return tuple(resultado_final)
        else:
            # Si existe, lo convertimos a lista para rellenar si faltan campos
            resultado_lista = list(resultado_consulta)
            if len(resultado_lista) < 9:
                resultado_lista += [None] * (9 - len(resultado_lista))
            
            # Rellenar None con defaults
            for idx, default in enumerate(defaults):
                if idx < len(resultado_lista) and resultado_lista[idx] is None:
                    resultado_lista[idx] = default
            
            return tuple(resultado_lista)

    except Exception as e:
        print("Error en la consulta:", e)
        return None
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conexion' in locals():
            conexion.close()


def get_db_field(busqueda, idx, default=""):
    """Safely extract a field from a DB row tuple.

    The DB query may not return all expected columns, so this helps avoid
    IndexError and makes the calling code more robust.

    Args:
        busqueda: A tuple or list returned by consulta_si_exite_el_id.
        idx: The column index to fetch.
        default: The value to return when the index is missing or value is None.
    """
    if not busqueda or idx < 0:
        return default
    if idx >= len(busqueda):
        return default
    value = busqueda[idx]
    return default if value is None else value

# Función para guardar el registro de acceso en la base de datos
def acceso_creditos_panel(ID, USER, PLAN, CREDITOS, ANTSPAM, HORA_REGISTRO):
    # (Tus prints se quedan igual)
    print(ID); print(USER); print(PLAN); print(CREDITOS); print(ANTSPAM); print(HORA_REGISTRO)
    
    try:
        # Establecer la conexión a la base de datos
        conexion = conectar_mysql()
        
        if conexion:
            cursor = conexion.cursor()

            # CORRECCIÓN 1: Usamos CURRENT_TIMESTAMP (SQLite) en lugar de NOW()
            # CORRECCIÓN 2: Asegúrate de que los ? coincidan con los datos enviados
            consulta = "INSERT INTO usuarios (id, user, plan, creditos, antispam, registro) VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)"
            
            # Mandamos los 5 datos que tienes preparados
            datos = (ID, USER, PLAN, CREDITOS, ANTSPAM)
            
            # Ejecutar la consulta
            cursor.execute(consulta, datos)
            
            # Confirmar la transacción
            conexion.commit()
            
            # Cerrar
            cursor.close()
            conexion.close()
            
            print("✅ Registro guardado correctamente en pedata.db")
        else:
            print("Error: No se pudo conectar a la base de datos.")
            
    except Exception as error: # Cambié mysql.connector.Error por Exception
        print(f"Error al guardar el registro: {error}")

@bot.message_handler(commands=["register"])
def cmd_register(message):
    # -*- coding: utf-8 -*-

    user_id = message.from_user.id
    hfirst_name = message.from_user.first_name
    usernombre= f"{hfirst_name}"


    print("ID",user_id)

    busqueda_id=consulta_si_exite_el_id(user_id)
    if busqueda_id:
        markup = InlineKeyboardMarkup(row_width=2)
        creditos = InlineKeyboardButton("🔥Comprar créditos aquí🔥", url="https://t.me/Dev_MRX00")
        markup.add(creditos)
        bot.reply_to(message, f"[⚠️] Estimado <a href='tg://user?id={user_id}'>{usernombre}</a> ,ya estas registrado.", parse_mode="html",reply_markup=markup)
        return




    # Obtener la fecha actual
    fecha_hora_actual = datetime.now()

    # Formatear la fecha en "día/mes/año"
    fecha_formateada = fecha_hora_actual.strftime("%d/%m/%Y")

    ID = user_id
    USER = hfirst_name
    PLAN = "BASICO"
    CREDITOS = 5
    ANTSPAM = 90
    FECHA_INICIO = ""
    FECHA_FINAL =""
    HORA_REGISTRO = fecha_formateada

    Infot = acceso_creditos_panel(ID,USER,PLAN,CREDITOS,ANTSPAM,HORA_REGISTRO)




    # Mensaje de registro exitoso con botón
    markup = InlineKeyboardMarkup(row_width=2)
    creditos = InlineKeyboardButton("🔥Comprar créditos aquí🔥", url="https://t.me/Dev_MRX00")
    markup.add(creditos)
    bot.reply_to(message, "Te has registrado correctamente. Por ser usuario nuevo, para conocer tu perfil usa /me.🔥", reply_markup=markup)


#####################################################################################################




def validador_admin_seller(user_id):
    try:
        conexion = conectar_mysql()
        # Establecer la conexión a la base de datos (asegúrate de haber definido 'conexion_mysql' previamente)
        cursor = conexion.cursor()

        # Ejecutar la consulta
        consulta = "SELECT * FROM admin WHERE id = ?"
        cursor.execute(consulta, (user_id,))
        
        # Obtener el resultado de la consulta
        resultado_consulta = cursor.fetchone()

        # Cerrar el cursor
        cursor.close()
        

        return resultado_consulta

    except Exception as e:
        print("Error en la consulta:", e)
        return None
    



def actualizar_plan_creditos(recipient_id,plan_correc,credits,tiempo_minimo):
    try:
        # Establecer la conexión a la base de datos
        conexion = conectar_mysql()
        
        # Verificar si la conexión se realizó correctamente
        if conexion.is_connected():
            # Crear el cursor
            cursor = conexion.cursor()

            # Consulta SQL para insertar el registro en la tabla correspondiente
            consulta = "UPDATE panel_creditos_admin SET PLAN = ?,CREDITOS =?, ANTSPAM = ? WHERE id = ?"

            datos = (plan_correc,credits,tiempo_minimo,recipient_id)
            
            # Ejecutar la consulta
            cursor.execute(consulta, datos)

            
            # Confirmar la transacción
            conexion.commit()
            print("Filas actualizadas:", cursor.rowcount)
            
            # Cerrar el cursor y la conexión
            cursor.close()
            conexion.close()
            
            
        else:
            print("Error: No se pudo conectar a la base de datos.")
    except mysql.connector.Error as error:
        print(f"Error al guardar el registro de acceso: {error}")



@bot.message_handler(commands=["add","ADD"])
def cmd_cred(message):
    user_id = message.from_user.id
    hfirst_name = message.from_user.first_name
    args = message.text.split()



    #LADO DEL SERVIIDRO SQL

    resultado_consulta = validador_admin_seller(user_id)


    if resultado_consulta is None:
        # Cerrar la conexión antes de devolver la respuesta
        bot.reply_to(message, "❰👺❱ Lo siento, no tienes permiso para realizar esta acción.")
        return



    
    if len(args) != 3 or not (args[1].lstrip('-').isdigit()):
        bot.reply_to(message, "❰❗️❱ Debes proporcionar una cantidad válida de créditos. Ejemplo: /crd 150 STANDAR")
        return


    credits = int(args[1]) 
    plan_crd= args[2]
    verifcador_palabra = determinar_plan_tiempo(plan_crd)
    plan_correc, tiempo_minimo = verifcador_palabra


    if plan_correc not in plan_crd:    
        bot.reply_to(message, "❰❗️❱ Debes proporcionar palabra correcta. Ejemplo: /crd 150 STANDAR,GOLD,HAKER")
        return
    
    print(plan_crd)


    
    
    # Otorgar créditos al usuario mencionado
        
    if message.reply_to_message and message.reply_to_message.from_user:
        recipient_id = message.reply_to_message.from_user.id
        user_id = message.reply_to_message.from_user.id
        recipient_name = message.reply_to_message.from_user.first_name



        # Guardar la cantidad de créditos del destinatario en un archivo o base de datos
        busqueda_id = consulta_si_exite_el_id(user_id)
        if busqueda_id is None:
            bot.reply_to(message, f"❰❗️❱ Administrador el usuario <a href='tg://user?id={user_id}'>{recipient_name}</a> no esta registrado", parse_mode="html")
            return
        


        mandar = actualizar_plan_creditos(recipient_id,plan_correc,credits,tiempo_minimo)

        bot.reply_to(message, f"<b><i>✨ Estimado {recipient_name},</i></b>\n\n<b><i>¡Excelentes noticias! Tu cuenta ha sido actualizada por el vendedor {hfirst_name}:</i></b>\n\n<b>🌟 Plan:</b> <code>{plan_correc}</code>\n<b>💳 Saldo:</b> <code>{credits} crd</code>\n<b>🛡️ Antispam:</b> <code>{tiempo_minimo}</code>", parse_mode="html")


        user_id = '6134512148'
        mensaje = f'🛍️ Venta Realizada\n\nEl vendedor <code>{hfirst_name}</code> ha realizado una venta a <code>{recipient_name}</code>.\n\nPlan adquirido: <b>{plan_correc}</b>\nTotal de créditos utilizados: <b>{credits}</b>'
        bot.send_message(chat_id=user_id, text=mensaje, parse_mode="html")











    else:
        bot.reply_to(message, "[❗️] Debes responder a un mensaje de usuario para otorgarle créditos.")





#############################################################################################################





def actualizar_plan_creditos_VIP(recipient_id,plan_correc,credits,tiempo_minimo,FECHA_INICIO_PLAN,FECHA_FINAL_PLAN):
    try:
        # Establecer la conexión a la base de datos
        conexion = conectar_mysql()
        
        # Verificar si la conexión se realizó correctamente
        if conexion.is_connected():
            # Crear el cursor
            cursor = conexion.cursor()

            FECHA_FINAL_PLAN_formateada = FECHA_FINAL_PLAN.strftime('%Y-%m-%d')

            # Consulta SQL para insertar el registro en la tabla correspondiente
            consulta = "UPDATE panel_creditos_admin SET PLAN = ?,CREDITOS = ?, ANTSPAM = ?, FECHA_INICIO_PLAN = ?, FECHA_FINAL_PLAN = ? WHERE id = ?"

            datos = (plan_correc,credits,tiempo_minimo,FECHA_INICIO_PLAN,FECHA_FINAL_PLAN_formateada,recipient_id)
            
            # Ejecutar la consulta
            cursor.execute(consulta, datos)

            
            # Confirmar la transacción
            conexion.commit()
            print("Filas actualizadas:", cursor.rowcount)
            
            # Cerrar el cursor y la conexión
            cursor.close()
            conexion.close()
            
            
        else:
            print("Error: No se pudo conectar a la base de datos.")
    except mysql.connector.Error as error:
        print(f"Error al guardar el registro de acceso: {error}")


@bot.message_handler(commands=["vip","VIP"])
def cmd_cred(message):
    user_id = message.from_user.id
    hfirst_name = message.from_user.first_name
    args = message.text.split()



    #LADO DEL SERVIIDRO SQL

    resultado_consulta = validador_admin_seller(user_id)


    if resultado_consulta is None:
        # Cerrar la conexión antes de devolver la respuesta
        bot.reply_to(message, "❰👺❱ Lo siento, no tienes permiso para realizar esta acción.")
        return

    # Verificar si se proporcionó un argumento válido
    if len(args) != 2 or not args[1].isdigit():
        bot.reply_to(message, "❰❗️❱ Debes proporcionar una cantidad válida de créditos. Ejemplo: /vip 7")
        return

    days = int(args[1]) 



    # Verificar si los días son válidos (7, 15, o 30)
    if days not in [1, 2 ,3 ,4 ,5 ,6 ,7 , 8 , 9 , 10 , 11 ,12 ,13, 14, 15,16,17 ,18,19,20,21,22,23,24,25,26,27,28,29, 30,31,32, 33, 60, 64,90]:
        bot.reply_to(message, "❰❗️❱ Solo se permiten valores de 1, 15 , 30 , 60 días.")
        return
    



    if message.reply_to_message and message.reply_to_message.from_user:
        recipient_id = message.reply_to_message.from_user.id
        user_id = message.reply_to_message.from_user.id
        recipient_name = message.reply_to_message.from_user.first_name
        # Guardar la cantidad de créditos del destinatario en un archivo o base de datos


        busqueda_id = consulta_si_exite_el_id(user_id)
        if busqueda_id is None:
            bot.reply_to(message, f"❰❗️❱ Administrador el usuario <a href='tg://user?id={user_id}'>{recipient_name}</a> no esta registrado", parse_mode="html")
            return
        


        plan_correc="HACKER"
        tiempo_minimo = "25"

        credits = "50000"

        import datetime

        # Obtener la cantidad de días a sumar
        dias_a_sumar = days  # Puedes cambiar este número a tu elección

        # Obtener la fecha actual (sin la hora)
        FECHA_INICIO_PLAN = datetime.now().date()

        # Sumar días a la fecha actual
        FECHA_FINAL_PLAN = FECHA_INICIO_PLAN + datetime.timedelta(days=dias_a_sumar)

        

        # Imprimir la fecha actual y la fecha futura
        print("Fecha y hora actual:", FECHA_INICIO_PLAN)
        print(f"Fecha y hora {dias_a_sumar} días en el futuro:", FECHA_FINAL_PLAN)






    




        mandar = actualizar_plan_creditos_VIP(recipient_id,plan_correc,credits,tiempo_minimo,FECHA_INICIO_PLAN,FECHA_FINAL_PLAN)

        bot.reply_to(message, f"<b><i>✨ Estimado {recipient_name},</i></b>\n\n<b><i>¡Excelentes noticias! Tu cuenta ha sido actualizada por el vendedor {hfirst_name}:</i></b>\n\n<b>🌟 Plan:</b> <code>Inlimitado</code>\n<b>💳 Saldo:</b> <code> ♾ crd</code>\n🎉 Fecha de vencimiento: {FECHA_FINAL_PLAN}\n<b>🛡️ Antispam:</b> <code>{tiempo_minimo}</code>", parse_mode="html")



        user_id = '6134512148'
        mensaje = f'🛍️ Venta Realizada\n\nEl vendedor <code>{hfirst_name}</code> ha realizado una venta a <code>{recipient_name}</code>.\n\nPlan adquirido: <b>{plan_correc}</b>\nTotal de créditos utilizados: <b>{credits}</b>'
        bot.send_message(chat_id=user_id, text=mensaje, parse_mode="html")










    else:
        bot.reply_to(message, "[❗️] Debes responder a un mensaje de usuario para otorgarle créditos.")







##################################################################################################################

#no olvida falta cambiar rauta de la foto para tu vps 
@bot.message_handler(commands=["me", "ME"])
def cmd_me(message):
    user_id = message.from_user.id
    getuser = message.from_user.username or "No tiene"
    hfirst_name = message.from_user.first_name
    
    bot.send_chat_action(message.chat.id, "typing")

    busqueda = consulta_si_exite_el_id(user_id)

    if busqueda:
        # --- EXTRACCIÓN DE DATOS ---
        ids = get_db_field(busqueda, 0, None)
        nombres = get_db_field(busqueda, 1, hfirst_name)
        plan = get_db_field(busqueda, 2, "BASICO")
        creditos = int(get_db_field(busqueda, 3, 0) or 0)
        Fecha_del_registro = get_db_field(busqueda, 5, "Sin fecha")
        caduca = get_db_field(busqueda, 6, "N/A")

        # Lógica de créditos infinitos
        valor_cred = "∞" if 5000 <= creditos <= 50000 else creditos
        
        estado_perfil = "Activo"
        dias_restantes = f"{caduca} días restantes" if caduca != "N/A" else "Sin plan activo"

        # --- DISEÑO DEL MENSAJE ---
        mensaje_perfil = (
            "<b>╔═════════════════╗</b>\n"
            "<b>║        𝓟𝓮𝓻𝓯𝓲𝓵 𝓭𝓮 𝓤𝓼𝓾𝓪𝓻𝓲𝓸     </b>\n"
            "<b>╚═════════════════╝</b>\n"
            f"<b>➥ ID             :</b> <code>{user_id}</code>\n"
            f"<b>➥ Nombre         :</b> <b>{nombres}</b>\n"
            f"<b>➥ Usuario        :</b> @{getuser}\n"
            f"<b>➥ Rol            :</b> {plan}\n"
            f"<b>➥ Créditos       :</b> {valor_cred}\n"
            f"<b>➥ Estado         :</b> {estado_perfil}\n"
            f"<b>➥ Créditos Inf.  :</b> {dias_restantes}\n"
            f"<b>➥ Fecha Registro  :</b> {Fecha_del_registro}"
        )

        # --- CONFIGURACIÓN DEL BOTÓN ---
        markup = InlineKeyboardMarkup()
        btn_grupo = InlineKeyboardButton("☘️ Grupo Oficial ☘️", url="https://t.me/+1kxPWMqcyBpiMzhh")
        markup.add(btn_grupo)

        # --- ENVÍO CON CORRECCIÓN DE SINTAXIS ---
        try:
            with open('FOTOS_INICIO/me.jpg', 'rb') as foto1:
                bot.send_chat_action(message.chat.id, "upload_photo")
                bot.send_photo(
                    message.chat.id, 
                    foto1, 
                    caption=mensaje_perfil, 
                    parse_mode="html",
                    reply_markup=markup  # Asegúrate de que esta coma y el paréntesis de abajo estén así
                )
        except FileNotFoundError:
            # Si la foto no existe, enviamos solo el mensaje
            bot.send_message(
                message.chat.id, 
                mensaje_perfil, 
                parse_mode="html", 
                reply_markup=markup
            )




##################################################################################################################


@bot.message_handler(commands=["cmds"])
def hola(message):
    hfirst_name = message.from_user.first_name
    user_id = message.from_user.id

    # Teclado con los nombres de la imagen
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🔎 RENIEC", callback_data="reniec"),
         InlineKeyboardButton("📜 SUNAT", callback_data="sunat"),
        InlineKeyboardButton("🚗 VEHICULOS", callback_data="VEHICULOS"),
        InlineKeyboardButton("⚡ GENERADORES", callback_data="GENERADORES"),
        InlineKeyboardButton("🛡️ SEGUROS", callback_data="SEGUROS"),
        InlineKeyboardButton("🚨 ANTECEDENTES", callback_data="ANTECEDENTES"),
        InlineKeyboardButton("📱 TELEFONÍA", callback_data="OSIPTEL"),
        InlineKeyboardButton("🏢 SUNARP", callback_data="SUNARP"),
        InlineKeyboardButton("👥 FAMILIARES", callback_data="FAMILIARES"),
        InlineKeyboardButton("🔍 SEEKER VIP", callback_data="SEEKER_VIP"),
        InlineKeyboardButton("🎫 VOUCHERS", callback_data="VOUCHERS"),
        InlineKeyboardButton("➕ EXTRAS", callback_data="EXTRAS")
    )
    # El botón VIP suele ir solo al final
    keyboard.row(InlineKeyboardButton("💎 VIP", callback_data="VIP"))

    # Texto con el estilo de la imagen
    
    caption_text = (
        f"✦ <b>𝙃𝙤𝙡𝙖, {hfirst_name} │ ID:</b> <code>{user_id}</code>\n\n"
        f"<i>𝘉𝘪𝘦𝘯𝘷𝘦𝘯𝘪𝘥𝘰 𝘢 𝘶𝘯 𝘴𝘪𝘴𝘵𝘦𝘮𝘢 𝘥𝘦𝘴𝘢𝘳𝘳𝘰𝘭𝘭𝘢𝘥𝘰 𝘱𝘢𝘳𝘢 𝘱𝘦𝘳𝘴𝘰𝘯𝘢𝘴 𝘲𝘶𝘦 𝘣𝘶𝘴𝘤𝘢𝘯 𝘳𝘢́𝘱𝘪𝘥𝘦𝘻 𝘺 𝘱𝘳𝘦𝘤𝘪𝘴𝘪𝘰́𝘯.</i>\n\n"
        f"⟡ <b>𝙀𝙭𝙥𝙡𝙤𝙧𝙖 𝙡𝙖𝙨 𝙤𝙥𝙘𝙞𝙤𝙣𝙚𝙨 𝙙𝙞𝙨𝙥𝙤𝙣𝙞𝙗𝙡𝙚𝙨 𝙮 𝙙𝙚𝙨𝙘𝙪𝙗𝙧𝙚 𝙡𝙤 𝙦𝙪𝙚 𝙣𝙚𝙘𝙚𝙨𝙞𝙩𝙖𝙨 𝙚𝙣 𝙘𝙪𝙚𝙨𝙩𝙞𝙤́𝙣 𝙙𝙚 𝙨𝙚𝙜𝙪𝙣𝘥𝙤­s.</b>\n\n"
        f"⫸ <b>𝙎𝙀𝙇𝙀𝘾𝘾𝙄𝙊𝙉𝘼 𝙐𝙉𝘼 𝙊𝙋𝘾𝙄𝙊́𝙉 𝘿𝙀𝙇 𝙈𝙀𝙉𝙐́ ➾</b>"
    )

    with open('FOTOS_INICIO/cmds.jpg', 'rb') as principal_foto:
        bot.send_chat_action(message.chat.id, "upload_photo")
        msg = bot.send_photo(
            message.chat.id, 
            principal_foto,
            caption=caption_text,
            reply_markup=keyboard, 
            parse_mode="html"
        )
        mensajes_por_usuario[user_id] = msg.message_id


@bot.callback_query_handler(func=lambda call: call.data == "pagina_principal")
def handle_pagina_principal_callback(call):
    hfirst_name = call.from_user.first_name
    user_id = call.from_user.id
    message_id = call.message.message_id

    # Reutilizamos el mismo teclado
    keyboard = InlineKeyboardMarkup(row_width=2)
    keyboard.add(
        InlineKeyboardButton("🔎 RENIEC", callback_data="reniec"),
        InlineKeyboardButton("📜 SUNAT", callback_data="sunat"),
        InlineKeyboardButton("🚗 VEHICULOS", callback_data="VEHICULOS"),
        InlineKeyboardButton("⚡ GENERADORES", callback_data="GENERADORES"),
        InlineKeyboardButton("🛡️ SEGUROS", callback_data="SEGUROS"),
        InlineKeyboardButton("🚨 ANTECEDENTES", callback_data="ANTECEDENTES"),
        InlineKeyboardButton("📱 TELEFONÍA", callback_data="OSIPTEL"),
        InlineKeyboardButton("🏢 SUNARP", callback_data="SUNARP"),
        InlineKeyboardButton("👥 FAMILIARES", callback_data="FAMIALI"),
        InlineKeyboardButton("🔍 SEEKER VIP", callback_data="SEEKER_VIP"),
        InlineKeyboardButton("🎫 VOUCHERS", callback_data="VOUCHERS"),
        InlineKeyboardButton("➕ EXTRAS", callback_data="EXTRAS")
    )
    keyboard.row(InlineKeyboardButton("💎 VIP", callback_data="VIP"))

    # Texto idéntico para que al volver se vea igual
    caption_text = (
        f"✦ <b>𝙃𝙤𝙡𝙖, {hfirst_name} │ ID:</b> <code>{user_id}</code>\n\n"
        f"<i>𝘉𝘪𝘦𝘯𝘷𝘦𝘯𝘪𝘥𝘰 𝘢 𝘶𝘯 𝘴𝘪𝘴𝘵𝘦𝘮𝘢 𝘥𝘦𝘴𝘢𝘳𝘳𝘰𝘭𝘭𝘢𝘥𝘰 𝘱𝘢𝘳𝘢 𝘱𝘦𝘳𝘴𝘰𝘯𝘢𝘴 𝘲𝘶𝘦 𝘣𝘶𝘴𝘤𝘢𝘯 𝘳𝘢́𝘱𝘪𝘥𝘦𝘻 𝘺 𝘱𝘳𝘦𝘤𝘪𝘴𝘪𝘰́𝘯.</i>\n\n"
        f"⟡ <b>𝙀𝙭𝙥𝙡𝙤𝙧𝙖 𝙡𝙖𝙨 𝙤𝙥𝙘𝙞𝙤𝙣𝙚𝙨 𝙙𝙞𝙨𝙥𝙤𝙣𝙞𝙗𝙡𝙚𝙨 𝙮 𝙙𝙚𝙨𝙘𝙪𝙗𝙧𝙚 𝙡𝙤 𝙦𝙪𝙚 𝙣𝙚𝙘𝙚𝙨𝙞𝙩𝙖𝙨 𝙚𝙣 𝙘𝙪𝙚𝙨𝙩𝙞𝙤́𝙣 𝙙𝙚 𝙨𝙚𝙜𝙪𝙣𝘥𝙤­s.</b>\n\n"
        f"⫸ <b>𝙎𝙀𝙇𝙀𝘾𝘾𝙄𝙊𝙉𝘼 𝙐𝙉𝘼 𝙊𝙋𝘾𝙄𝙊́𝙉 𝘿𝙀𝙇 𝙈𝙀𝙉𝙐́ ➾</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=call.message.chat.id, 
            message_id=message_id, 
            caption=caption_text,
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)

# --- CALLBACK PARA RENIEC PÁGINA 1 ---
@bot.callback_query_handler(func=lambda call: call.data == "reniec")
def handle_reniec_p1(call):
    user_id = call.from_user.id
    message_id = call.message.message_id

    # Botones de navegación
    btn_next = InlineKeyboardButton("➡️ Siguiente", callback_data="reniec_p2")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_home, btn_next)

    text_p1 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        "<b>❰📍❱ Reniec NV-00 ❰ FREE ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/dnifree 44443333</code>\n"
        "Consumo ➣ 0 créditos\n"
        "Respuesta ➣ Datos básicos en texto\n\n"
        
        "<b>❰📍❱ Reniec Búsqueda por Nombres ❰ PREMIUM ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/nm lismeli|romaina|silva</code>\n"
        "Consumo ➣ 2 créditos\n"
        "Respuesta ➣ Número del documento, nombres y edad\n\n"
        
        "<b>❰📍❱ Reniec NV-04 ❰ PREMIUM ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/dnit 44443333</code>\n"
        "Consumo ➣ 3 créditos\n"
        "Respuesta ➣ Datos completos en texto e imagen del rostro\n\n"
        "<b>Página 1/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=call.message.chat.id, 
            message_id=message_id, 
            caption=text_p1,
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No ejecutaste este comando.', show_alert=True)

# --- CALLBACK PARA RENIEC PÁGINA 2 ---
@bot.callback_query_handler(func=lambda call: call.data == "reniec_p2")
def handle_reniec_p2(call):
    user_id = call.from_user.id
    message_id = call.message.message_id

    # Botones de navegación (Atrás y Home)
    btn_back = InlineKeyboardButton("⬅️ Anterior", callback_data="reniec")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_back, btn_home)

    text_p2 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        "<b>❰📍❱ Reniec NV-03 ❰ PREMIUM ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/c4a 44443333</code>\n"
        "Consumo ➣ 3 créditos\n"
        "Respuesta ➣ Ficha reniec azul\n\n"
        
        "<b>❰📍❱ Reniec NV-05 ❰ PREMIUM ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/c4b 44443333</code>\n"
        "Consumo ➣ 3 créditos\n"
        "Respuesta ➣ Ficha reniec blanca\n\n"
        
        "<b>❰📍❱ Reniec NV-06 ❰ PREMIUM ❱</b>\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➣ <code>/c4c 44443333</code>\n"
        "Consumo ➣ 5 créditos\n"
        "Respuesta ➣ Ficha reniec v2\n\n"
        "<i>Has llegado a la última página</i>\n\n"
        "<b>Página 2/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=call.message.chat.id, 
            message_id=message_id, 
            caption=text_p2,
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No ejecutaste este comando.', show_alert=True)



@bot.callback_query_handler(func=lambda call: call.data == "OSIPTEL")
def handle_telefonia_p1(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: 🏡 Menu y ❱ para ir a la P2
    keyboard = InlineKeyboardMarkup()
    btn_next = InlineKeyboardButton("➡️ Siguiente", callback_data="tel_p2")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_home, btn_next)

    text_p1 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[📱] ᴛᴇʟx ɪᴅᴇɴᴛɪғʏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/telx 999888777</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Titular por número de celular.\n\n"
        
        "<b>[📱] ᴛᴇʟs ᴘᴏʀ ᴅɴɪ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/tels 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Líneas asociadas a un DNI.\n\n"
        
        "<b>[📱] sᴇʀᴜᴍ ᴍᴀsɪᴠᴏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/serum 999888777</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Telefonia online (A TIEMPO REAL).\n\n"
        
        "<b>[📱] ᴄᴏɴsᴜʟᴛᴀ ᴏᴘᴇʀᴀᴅᴏʀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/op 999888777</code>\n"
        "Precio ➾ 5 Créditos\n"
        "Resultado ➾ Operador actual (Base de datos).\n\n"
        
        "<b>Página 1/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_p1, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)


@bot.callback_query_handler(func=lambda call: call.data == "tel_p2")
def handle_telefonia_p2(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: ❰ para volver a la P1 y 🏡 Menu
    keyboard = InlineKeyboardMarkup()
    btn_back = InlineKeyboardButton("⬅️ Anterior", callback_data="TELEFONIA")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_back, btn_home)

    text_p2 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[📱] ᴄʟᴀʀᴏ ᴏɴʟɪɴᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/claro 999888777</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Titular por número CLARO realtime.\n\n"
        
        "<b>[📱] ᴍᴏᴠɪsᴛᴀʀ ᴏɴʟɪɴᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/movistar 999888777</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Titular por número MOVISTAR realtime.\n\n"
        
        "<b>[📱] ʙɪᴛᴇʟ ᴏɴʟɪɴᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/bitel 999888777</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Titular por número BITEL realtime.\n\n"
        
        "<b>[📱] ᴄᴏɴsᴜʟᴛᴀ ᴄᴇʟx - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/celx 12345678</code>\n"
        "Precio ➾ 3 Créditos\n"
        "Resultado ➾ Buscar información de titulares.\n\n"
        
        "<i>Has llegado a la última página.</i>\n\n"
        "<b>Página 2/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_p2, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == "GENERADORES")
def handle_generadores_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botón único para volver al menú
    keyboard = InlineKeyboardMarkup()
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard.add(btn_home)

    text_gen = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[⚡] GENERADOR YAPE - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/yape</code>\n"
        "Precio ➾ 2 créditos\n"
        "Ejemplo: <code>/yape Juan Perez|321|Yape|50</code>\n"
        "Resultado ➾ Generador de Capturas Yape/Plin/Agora/BIM.\n\n"
        
        "<b>[⚡] GENERADOR PLIN - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/plin</code>\n"
        "Precio ➾ 2 créditos\n"
        "Ejemplo: <code>/plin Juan Perez|321|Yape|50</code>\n"
        "Resultado ➾ Generador de Capturas Plin/Yape/Agora/BIM.\n\n"
        
        "<b>[⚡] FICHA RENIEC AZUL - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/c4a 44443333</code>\n"
        "Precio ➾ 5 créditos\n"
        "Ejemplo: <code>/c4a 44443333</code>\n"
        "Resultado ➾ Ficha RENIEC azul con datos completos del DNI.\n\n"
        
        "<b>[⚡] FICHA RENIEC BLANCA - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/c4b 44443333</code>\n"
        "Precio ➾ 5 créditos\n"
        "Ejemplo: <code>/c4b 44443333</code>\n"
        "Resultado ➾ Ficha RENIEC blanca con datos completos del DNI.\n\n"
        
        "<b>Página 1/1</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_gen, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)






@bot.callback_query_handler(func=lambda call: call.data == "sunat")
def handle_sunat_callback(call):
    # Lógica para la sección SUNAT (estilo NEUROX DATA)
    user_id = call.from_user.id
    chat_id = call.message.chat.id
    message_id = call.message.message_id

    # Botón único para volver al menú principal
    keyboard = InlineKeyboardMarkup()
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard.add(btn_home)

    text_sunat = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[📜] RUC POR DNI - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➾ <code>/rucdni 44445555</code>\n"
        "Consumo ➾ 10 créditos\n"
        "Respuesta ➾ Busca RUC10 asociado a un número de DNI.\n\n"
        
        "<b>[📜] RUC POR RAZON SOCIAL - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➾ <code>/rucsocial ACME SAC</code>\n"
        "Consumo ➾ 10 créditos\n"
        "Respuesta ➾ Busca número de RUC por nombre de empresa.\n\n"
        
        "<b>[📜] CONSULTA RUC - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Uso ➾ <code>/ruc 20123456789</code>\n"
        "Consumo ➾ 5 créditos\n"
        "Respuesta ➾ Obtiene la Ficha RUC20 comercial completa.\n\n"
        
        "<b>[📜] CONSULTA SUNAT PDF - PREMIUM</b>\n\n"
        "Uso ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/sunatpdf 20123456789</code>\n"
        "Consumo ➾ 5 créditos\n"
        "Respuesta ➾ Genera la Ficha SUNAT oficial en formato PDF.\n\n"
        
        "<b>Página 1/1</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_sunat, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar esta opción.', show_alert=True)




# ==========================================
# SECCIÓN: VEHICULARES (PÁGINA 1)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "VEHICULOS")
def handle_vehiculares_p1(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: 🏡 Menu y ❱ para ir a la P2
    keyboard = InlineKeyboardMarkup()
    btn_next = InlineKeyboardButton("➡️ Siguiente", callback_data="veh_p2")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_home, btn_next)

    text_p1 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🚗] ᴘʟᴀᴄᴀ ᴛᴇxᴛᴏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/placa ABC123</code>\n"
        "Precio ➾ 2 Créditos\n"
        "Resultado ➾ Detalles del vehículo en formato texto.\n\n"
        
        "<b>[🚗] ɪᴍᴀɢᴇɴ ᴘʟᴀᴄᴀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/implaca ABC123</code>\n"
        "Precio ➾ 4 Créditos\n"
        "Resultado ➾ Imagen de la tarjeta vehicular.\n\n"
        
        "<b>[🚗] sᴏᴀᴛ ᴠɪɢᴇɴᴛᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/soat ABC123</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Consulta de SOAT en formato PDF.\n\n"
        
        "<b>[🚗] ᴛɪᴠᴇ ᴅɪɢɪᴛᴀʟ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/tive ABC123</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Tarjeta TIVE Oficial en formato PDF.\n\n"
        
        "<b>Página 1/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p1, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)


# ==========================================
# SECCIÓN: VEHICULARES (PÁGINA 2)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "veh_p2")
def handle_vehiculares_p2(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: ❰ para volver a la P1 y 🏡 Menu
    keyboard = InlineKeyboardMarkup()
    btn_back = InlineKeyboardButton("⬅️ Anterior", callback_data="VEHICULOS")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_back, btn_home)

    text_p2 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🚗] ᴛɪᴠᴇ ᴀʟᴛᴇʀɴᴀᴛɪᴠᴀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/tivep ABC123</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ TIVE versión secundaria en PDF.\n\n"
        
        "<b>[🚗] ʟɪᴄᴇɴᴄɪᴀ ᴍᴛᴄ ᴏɴʟɪɴᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/licencia 45454545</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Consulta de brevete online (Récord).\n\n"
        
        "<b>[🚗] ʟɪᴄᴇɴᴄɪᴀ ᴍᴛᴄ ᴘᴅғ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/licenpdf 45454545</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Consulta de brevete en formato PDF.\n\n"
        
        "<b>[🚗] ʀᴇᴠɪsɪᴏɴ ᴛᴇᴄɴɪᴄᴀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/revitec ABC123</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Revisiones técnicas vigentes del vehículo.\n\n"
        
        "<b>Página 2/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p2, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)



# ==========================================
# SECCIÓN: SEGUROS (PÁGINA 1)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "SEGUROS")
def handle_seguros_p1(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: 🏡 Menu y ❱ para ir a la P2
    keyboard = InlineKeyboardMarkup()
    btn_next = InlineKeyboardButton("➡️ Siguiente", callback_data="seg_p2")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_home, btn_next)

    text_p1 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🏥] ᴇssᴀʟᴜᴅ ᴀᴄʀᴇᴅɪᴛᴀᴄɪᴏɴ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/essalud 44445555</code>\n"
        "Precio ➾ 11 Créditos\n"
        "Resultado ➾ Acreditación y Centro Asistencial detallado.\n\n"
        
        "<b>[🏥] sɪs ᴀғɪʟɪᴀᴄɪᴏɴ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/sis 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Consulta de afiliación SIS activa.\n\n"
        
        "<b>Página 1/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p1, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)


# ==========================================
# SECCIÓN: SEGUROS (PÁGINA 2 - DESCANSOS)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "seg_p2")
def handle_seguros_p2(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: ❰ para volver a la P1 y 🏡 Menu
    keyboard = InlineKeyboardMarkup()
    btn_back = InlineKeyboardButton("⬅️ Anterior", callback_data="SEGUROS")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_back, btn_home)

    text_p2 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🏥] ᴅᴇsᴄᴀɴsᴏ ᴇssᴀʟᴜᴅ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/dessalud Nom|DNI|Mot</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Descanso médico EsSalud escaneable QR.\n\n"
        
        "<b>[🏥] ᴅᴇsᴄᴀɴsᴏ ᴍɪɴsᴀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/dminsa Nom|DNI|Mot</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Descanso médico Minsa escaneable QR.\n\n"
        
        "<b>Página 2/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p2, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)








# ==========================================
# SECCIÓN: ANTECEDENTES (PÁGINA 1)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "ANTECEDENTES")
def handle_antecedentes_p1(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: 🏡 Menu y ❱ para ir a la P2
    keyboard = InlineKeyboardMarkup()
    btn_next = InlineKeyboardButton("➡️ Siguiente", callback_data="ant_p2")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_home, btn_next)

    text_p1 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🚨] ᴀɴᴛᴇᴄᴇᴅᴇɴᴛᴇs ᴘᴏʟɪᴄɪᴀʟᴇs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/antpol 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Ficha de antecedentes PNP actualizada.\n\n"
        
        "<b>[🚨] ᴀɴᴛᴇᴄᴇᴅᴇɴᴛᴇs ᴊᴜᴅɪᴄɪᴀʟᴇs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/antjud 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Ficha de antecedentes INPE detallada.\n\n"
        
        "<b>[🚨] ᴀɴᴛᴇᴄᴇᴅᴇɴᴛᴇs ᴘᴇɴᴀʟᴇs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/antpen 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Certificado antecedentes Poder Judicial.\n\n"
        
        "<b>Página 1/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p1, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)


# ==========================================
# SECCIÓN: POLICIALES (PÁGINA 2)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "ant_p2")
def handle_antecedentes_p2(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botones: ❰ para volver a la P1 y 🏡 Menu
    keyboard = InlineKeyboardMarkup()
    btn_back = InlineKeyboardButton("⬅️ Anterior", callback_data="ANTECEDENTES")
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard = InlineKeyboardMarkup().add(btn_back, btn_home)

    text_p2 = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🚨] ᴅᴇɴᴜɴᴄɪᴀs ᴘᴇɴᴀʟᴇs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/denuncias 44445555</code>\n"
        "Precio ➾ 18 Créditos\n"
        "Resultado ➾ Lista completa de denuncias en formato PDF.\n\n"
        
        "<b>[🚨] ᴅᴇɴᴜɴᴄɪᴀs ᴠᴇʜɪᴄᴜʟᴏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/pladenuncias ABC123</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Denuncias policiales asociadas a la placa.\n\n"
        
        "<i>Has llegado a la última página.</i>\n\n"
        "<b>Página 2/2</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(chat_id=chat_id, message_id=message_id, 
                                 caption=text_p2, reply_markup=keyboard, parse_mode="html")
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)





# ==========================================
# SECCIÓN: SUNARP (PÁGINA ÚNICA)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "SUNARP")
def handle_sunarp_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botón único para volver al menú principal
    keyboard = InlineKeyboardMarkup()
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard.add(btn_home)

    text_sunarp = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🏢] ʙᴏʟᴇᴛᴀ ɪɴғᴏʀᴍᴀᴛɪᴠᴀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/bol ABC123</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Boleta SUNARP Oficial en formato PDF.\n\n"
        
        "<b>[🏢] ᴛᴀʀᴊᴇᴛᴀ ᴘʀᴏᴘɪᴇᴅᴀᴅ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/tajpro ABC-123</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Tarjeta de Propiedad (2 caras) en PDF.\n\n"
        
        "<b>[🏢] ᴛᴀʀᴊᴇᴛᴀ ᴘʀᴏᴘɪᴇᴅᴀᴅ ᴀʟᴛ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/tarjpropdf ABC-123</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Tarjeta de Propiedad en PDF (Método 2).\n\n"
        
        "<b>[🏢] ᴘʀᴏᴘɪᴇᴅᴀᴅᴇs sᴜɴᴀʀᴘ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/propi 41442914</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Búsqueda de índice de propiedades por DNI.\n\n"
        
        "<b>Página 1/1</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_sunarp, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)




# ==========================================
# SECCIÓN: FAMILIARES (PÁGINA ÚNICA)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "FAMILIARES")
def handle_familiares_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botón único para volver al menú principal
    keyboard = InlineKeyboardMarkup()
    btn_home = InlineKeyboardButton("🏡 Menu", callback_data="pagina_principal")
    keyboard.add(btn_home)

    text_familia = (
        "<b>❰ #NEUROXDATAX ❱ ➣ NEUROX DATA</b>\n\n"
        
        "<b>[👥] ᴀʀʙᴏʟ ɢᴇɴᴇᴀʟᴏɢɪᴄᴏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/ag 44445555</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Árbol familiar detallado en formato TXT.\n\n"
        
        "<b>[👥] ᴀʀʙᴏʟ ᴠɪsᴜᴀʟ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/agv 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Genera el árbol familiar en formato imagen.\n\n"
        
        "<b>[👥] ᴀʀʙᴏʟ ᴠɪsᴜᴀʟ ᴘᴅғ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/agvpdf 44445555</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Árbol familiar completo en formato PDF.\n\n"
        
        "<b>[👥] ғᴀᴍɪʟɪᴀʀᴇs ʜᴏɢᴀʀ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/hogar 60636450</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Búsqueda de integrantes del hogar en PDF.\n\n"
        
        "<b>Página 1/1</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_familia, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)



@bot.callback_query_handler(func=lambda call: call.data == "SEEKER_VIP")
def handle_seeker_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id
    keyboard = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal"))

    text = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🔎] sᴇᴇᴋᴇʀ ғᴜʟʟ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/seeker 44445555</code>\n"
        "Precio ➾ 19 Créditos\n"
        "Resultado ➾ Reporte Seeker completo (PDF + TXT).\n\n"
        
        "<b>[🔎] sᴇᴇᴋᴇʀ ᴛᴇxᴛᴏ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/seekertex 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Reporte Seeker en formato solo texto.\n\n"
        
        "<b>[🔎] sᴇᴇᴋᴇʀ ᴛᴇʟᴇғᴏɴᴏs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/seekertel 44445555</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Lista de teléfonos vinculados de Seeker.\n\n"
        
        "<b>Página 1/1</b>"
    )
    bot.edit_message_caption(chat_id=chat_id, message_id=message_id, caption=text, reply_markup=keyboard, parse_mode="html")



@bot.callback_query_handler(func=lambda call: call.data == "VOUCHERS")
def handle_vouchers_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id
    keyboard = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal"))

    text = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[🎫] ɢᴇɴᴇʀᴀᴅᴏʀ ʏᴀᴘᴇ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/yape Nom|10|Fecha</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Captura de Yape en alta definición (HD).\n\n"
        
        "<b>[🎫] ɢᴇɴᴇʀᴀᴅᴏʀ ᴘʟɪɴ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/plin Nom|10|Fecha</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Captura de Plin en alta definición (HD).\n\n"
        
        "<b>Página 1/1</b>"
    )
    bot.edit_message_caption(chat_id=chat_id, message_id=message_id, caption=text, reply_markup=keyboard, parse_mode="html")


@bot.callback_query_handler(func=lambda call: call.data == "EXTRAS")
def handle_extras_neuro_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id
    
    keyboard = InlineKeyboardMarkup().add(InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal"))

    text = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[➕] ʀᴇᴄɪʙᴏ ᴅᴇ ʟᴜᴢ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/reciboluz 44445555</code>\n"
        "Precio ➾ 16 Créditos\n"
        "Resultado ➾ Genera recibo de luz oficial en PDF.\n\n"
        
        "<b>[➕] ʟɪᴄᴇɴᴄɪᴀs ᴍᴛᴄ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/licencia 44445555</code>\n"
        "Precio ➾ 15 Créditos\n"
        "Resultado ➾ Consulta de brevete detallado online.\n\n"
        
        "<b>[➕] ɢᴇᴏʟᴏᴄᴀʟɪᴢᴀᴄɪᴏɴ ɪᴘ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/ip 38.7.100.35</code>\n"
        "Precio ➾ 16 Créditos\n"
        "Resultado ➾ Ubicación geográfica exacta de una IP.\n\n"
        
        "<b>[➕] ᴘʀᴏᴘɪᴇᴅᴀᴅᴇ sᴜɴᴀʀᴘ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/propi 41442914</code>\n"
        "Precio ➾ 25 Créditos\n"
        "Resultado ➾ Índice de propiedades por DNI.\n\n"
        
        "<b>Página 1/1</b>"
    )

    # SISTEMA DE SEGURIDAD NEUROX
    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        # Alerta para usuarios entrometidos
        bot.answer_callback_query(
            call.id, 
            text='❌ No puedes usar este menú porque no ejecutaste el comando.', 
            show_alert=True
        )


# ==========================================
# SECCIÓN: VIP / PREMIUM (ESTILO NEUROX)
# ==========================================
@bot.callback_query_handler(func=lambda call: call.data == "VIP")
def handle_vip_callback(call):
    user_id = call.from_user.id
    message_id = call.message.message_id
    chat_id = call.message.chat.id

    # Botón para regresar al menú principal
    keyboard = InlineKeyboardMarkup()
    btn_home = InlineKeyboardButton("🔙 Volver", callback_data="pagina_principal")
    keyboard.add(btn_home)

    text_vip = (
        "<b>❰ #MRXDATA ❱ ➣ MRX DATA</b>\n\n"
        
        "<b>[💎] ʀᴇᴄᴏᴍᴘᴇɴsᴀs ʀǫʙ - PREMIUM</b>\n\n"
        "Estado ➣ Mantenimiento ❰⚠️❱\n"
        "Comando ➾ <code>/rqb 45454545</code>\n"
        "Precio ➾ 16 Créditos\n"
        "Resultado ➾ Consulta de RQ Vehicular y recompensas.\n\n"
        
        "<b>[💎] ᴅᴇᴜᴅᴀ ᴀʟɪᴍᴇɴᴛᴏs - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/redam 44445555</code>\n"
        "Precio ➾ 10 Créditos\n"
        "Resultado ➾ Consulta detallada de deudas por alimentos.\n\n"
        
        "<b>[💎] ɪɴғʀᴀᴄᴄɪᴏɴᴇs ᴅɴɪ - PREMIUM</b>\n\n"
        "Estado ➣ Operativo ❰✅❱\n"
        "Comando ➾ <code>/infradni 44445555</code>\n"
        "Precio ➾ 16 Créditos\n"
        "Resultado ➾ Lista de infracciones de tránsito por DNI.\n\n"
        
        "<b>Página 1/1</b>"
    )

    if user_id in mensajes_por_usuario and mensajes_por_usuario[user_id] == message_id:
        bot.edit_message_caption(
            chat_id=chat_id, 
            message_id=message_id, 
            caption=text_vip, 
            reply_markup=keyboard, 
            parse_mode="html"
        )
    else:
        bot.answer_callback_query(call.id, text='❌ No puedes usar este menú.', show_alert=True)





###############################################################################################################################################################

@bot.message_handler(commands=["buy"])
def cmd_buy(message):
    # Configuración de los botones (Dueños y Grupo)
    markup1 = InlineKeyboardMarkup(row_width=2)
    
    # Botones de Dueños (estilo fila doble como la imagen)
    url1 = InlineKeyboardButton("👑 DEV MRX", url="https://t.me/Dev_MRX00")
    url2 = InlineKeyboardButton("👑 LA CHAMA", url="https://t.me/LaChama_G5")
    url3 = InlineKeyboardButton("👑 ADRS", url="https://t.me/ADRS_Zafir")
    url4 = InlineKeyboardButton("👑 HACHI DOX", url="https://t.me/hachidox")
    
    # Botón de Grupo Oficial (Ocupa toda la fila abajo)
    url_grupo = InlineKeyboardButton("☘️ GRUPO OFICIAL ☘️", url="https://t.me/+1kxPWMqcyBpiMzhh")

    # Añadir al teclado
    markup1.add(url1, url2, url3, url4,)
    markup1.row(url_grupo)

    # Texto con el diseño exacto de la imagen
    mensaje = (
        "✨ <b>PLANES Y TARIFAS</b> ✨\n"
        "⚡ <b>By: <a href='https://t.me/Dev_MRX00'>#MRXDATA</a></b>\n\n"
        
        "⏳ <b>PLAN POR DIAS</b> ⏳\n\n"
        
        "<b>[💎] PREMIUM DIAMOND</b>\n\n"
        "- 07 DÍAS ➾ 10 SOLES\n"
        "- 15 DÍAS ➾ 20 SOLES\n"
        "- 30 DÍAS ➾ 40 SOLES\n"
        "- 60 DÍAS ➾ 70 SOLES\n"
        "- 90 DÍAS ➾ 120 SOLES\n\n"
        
        "💰 <b>PLAN POR CREDITOS</b> 💰\n\n"
        
        "<b>[💎] PREMIUM DIAMOND</b>\n\n"
        "- 250 + 20 CRED ➾ 10 SOLES\n"
        "- 500 + 20 CRED ➾ 18 SOLES\n"
        "- 1000 + 120 CRED ➾ 30 SOLES\n"
        "- 2200 + 80 CRED ➾ 45 SOLES\n"
        "- 5000 + 30 CRED ➾ 65 SOLES"
    )

    try:
        # Abrimos la foto usando 'with' para que se cierre sola correctamente
        with open('FOTOS_INICIO/buy.jpg', 'rb') as foto:
            bot.send_photo(
                chat_id=message.chat.id, 
                photo=foto,
                caption=mensaje, # Tu texto estilo Neurox
                parse_mode="html",
                reply_markup=markup1,
                reply_to_message_id=message.message_id,
                timeout=60  # <--- AGREGAMOS ESTO: Da 60 segundos para subir la foto
            )
    except Exception as e:
        # Si falla el envío de la foto, enviamos solo el texto para que el bot no se detenga
        print(f"Error al enviar foto: {e}")
        bot.send_message(
            message.chat.id, 
            mensaje, 
            parse_mode="html", 
            reply_markup=markup1
        )


#######################################################################################################################################

def cargar_datos_usuarios_baneados():
    try:
        with open('BAN_TOTAL/ids.json', 'r') as archivo_json:
            return json.load(archivo_json)
    except FileNotFoundError:
        return {}  # Devuelve un diccionario vacío si el archivo no existe



def comando_si_tiene_accesos(plan,comand,fecha_final):








    import datetime
    # Obtener la fecha y hora actual
    fecha_actual = datetime.now().date()

    # Imprimir la fecha y hora actual
    #print("La fecha :", fecha_actual)
    #print("La fecha tura :", fecha_final)


    fecataul = f"{fecha_actual}"
    fecfinal = f"{fecha_final}"






    if plan == "BASICO":
        if comand =="/dni":
            val = True

        elif comand =="/tel":
            val = True

        else:
            val = False

    elif plan == "STANDAR":
        if comand =="/dni":
            val = True
        elif comand =="/dnif":
            val = True 

        elif comand =="/nm":
            val = True

        elif comand =="/dnibd":
            val = True

        elif comand =="/telp":
            val = True

        elif comand =="/tel":
            val = True


        elif comand =="/c4":
            val = True

        elif comand =="/sbs":
            val = True
        elif comand =="/finan":
            val = True

        elif comand =="/tra":
            val = True

        elif comand =="/hogar":
            val = True

        elif comand =="/pre":
            val = True

        else:
            val = False



    elif plan == "GOLD":




        if comand =="/dni":
            val = True
        elif comand =="/dnif":
            val = True 

        elif comand =="/nm":
            val = True

        elif comand =="/plac":
            val = True

        elif comand =="/dnibd":
            val = True

        elif comand =="/c4tr":
            val = True

        elif comand =="/bitel":
            val = True

        elif comand =="/yape":
            val = True

        elif comand =="/plim":
            val = True


        elif comand =="/telp":
            val = True

        elif comand =="/tel":
            val = True


        elif comand =="/c4":
            val = True

        elif comand =="/sbs":
            val = True
        elif comand =="/finan":
            val = True

        elif comand =="/tra":
            val = True

        elif comand =="/hogar":
            val = True

        elif comand =="/mtc":
            val = True

        elif comand =="/metadatos":
            val = True

        elif comand =="/dniv":
            val = True


        elif comand =="/c4a":
            val = True


        elif comand =="/c4b":
            val = True

        elif comand =="/dnivel":
            val = True

        elif comand =="/ag":
            val = True


        elif comand =="/ub":
            val = True

        elif comand =="/pre":
            val = True

        elif comand =="/antpol":
            val = True

        elif comand =="/antjud":
            val = True

        elif comand =="/antpen":
            val = True

        elif comand =="/celx":
            val = True

        elif comand =="/bitel":
            val = True


        elif comand =="/fono":
            val = True

        elif comand =="/her":
            val = True

        elif comand =="/c4c":
            val = True

        elif comand =="/fis":
            val = True
        else:
            val = False







    #2024-01-06
    elif plan == "HACKER":
        if fecfinal:
            # Supongamos que "fecfinal" es la fecha final que has proporcionado, asegúrate de tenerla en el formato adecuado (por ejemplo, como un objeto datetime)
            if  fecataul >= fecfinal:
                #print("pasev2")
                val = False
            else:
                val = True
            
        else:

            print("comandos")

            if comand =="/dni":
                val = True
            elif comand =="/dnif":
                val = True 

            elif comand =="/nm":
                val = True

            elif comand =="/plac":
                val = True

            elif comand =="/dnibd":
                val = True
    
            elif comand =="/telp":
                val = True

            elif comand =="/tel":
                val = True

            elif comand =="/imei":
                val = True

            elif comand =="/c4tr":
                val = True

            elif comand =="/bitel":
                val = True

            elif comand =="/c4":
                val = True

            elif comand =="/yape":
                val = True

            elif comand =="/plim":
                val = True

            elif comand =="/sbs":
                val = True
            elif comand =="/finan":
                val = True

            elif comand =="/tra":
                val = True

            elif comand =="/hogar":
                val = True

            elif comand =="/mtc":
                val = True

            elif comand =="/metadatos":
                val = True
                
            elif comand =="/dniv":
                val = True


            elif comand =="/c4a":
                val = True


            elif comand =="/c4b":
                val = True

            elif comand =="/dnivel":
                val = True

            elif comand =="/ag":
                val = True

            elif comand =="/agdata":
                val = True

            elif comand =="/ub":
                val = True

            elif comand =="/pre":
                val = True

            elif comand =="/antpol":
                val = True

            elif comand =="/antjud":
                val = True

            elif comand =="/antpen":
                val = True

            elif comand =="/celx":
                val = True

            elif comand =="/bitel":
                val = True


            elif comand =="/fono":
                val = True

            elif comand =="/her":
                val = True

            elif comand =="/c4c":
                val = True

            elif comand =="/actn":
                val = True

            elif comand =="/actd":
                val = True

            elif comand =="/sune":
                val = True                

            elif comand =="/actm":
                val = True

            elif comand =="/actnbd":
                val = True

            elif comand =="/fis":
                val = True

            elif comand =="/det":
                val = True

            else:
                val = False

    else:
        
        val = False
    return val


def actulizar_creditos_consumidos(drgon,recipient_id):
    try:
        # Establecer la conexión a la base de datos
        conexion = conectar_mysql()
        
        # Verificar si la conexión se realizó correctamente
        if conexion.is_connected():
            # Crear el cursor
            cursor = conexion.cursor()

            # Consulta SQL para insertar el registro en la tabla correspondiente
            consulta = "UPDATE panel_creditos_admin SET CREDITOS = ? WHERE id = ?"

            datos = (drgon,recipient_id)
            
            # Ejecutar la consulta
            cursor.execute(consulta, datos)

            
            # Confirmar la transacción
            conexion.commit()
            print("Filas actualizadas:", cursor.rowcount)
            
            # Cerrar el cursor y la conexión
            cursor.close()
            conexion.close()
            
            
        else:
            print("Error: No se pudo conectar a la base de datos.")
    except mysql.connector.Error as error:
        print(f"Error al guardar el registro de acceso: {error}")






@bot.message_handler(commands=["dni","DNI"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/dni 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = get_db_field(busqueda, 3, "BASICO")

            creditos = int(get_db_field(busqueda, 4, 0) or 0)
            antpam = int(get_db_field(busqueda, 5, 0) or 0)
            caduca = get_db_field(busqueda, 8, "")
        


            comand = "/dni"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [DNI] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                plan = get_db_field(busqueda, 3, "BASICO")
                creditos = int(get_db_field(busqueda, 4, 0) or 0)
                antpam = int(get_db_field(busqueda, 5, 0) or 0)
                caduca = get_db_field(busqueda, 8, "")

                if creditos <= 0:
                    creditos_disponibles = False



                if creditos_disponibles:
                    # Re-check in case the database has changed
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = int(get_db_field(busqueda, 4, 0) or 0)

                    drgon = creditos - 2

                    if drgon < 0:
                        # Si no hay suficientes créditos
                        print("No tienes suficientes créditos para la consulta.")

                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                        

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"
                            

                            
                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("hacienod l consulta ")


                            response = requests.get(url, headers=headers)
                            print(response.status_code)

                            #status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")

                                else:
                                    global apePaterno , apeMaterno ,preNombres ,departamento, provincia

                                    
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                        
                                    UbigeoInei = respuesta["UbigeoInei"]
                                    UbigeoReniec = respuesta["UbigeoReniec"]
                                    UbigeoSunat = respuesta['UbigeoSunat']


                                    foto_codificada = respuesta["foto"]



                                    # Guardar la imagen en un archivo con ruta dinámica
                                    ruta_archivo = f"FOTOS_RE/foto1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                        

                    
                                    foto = open(f'FOTOS_RE/foto1.jpg', 'rb')
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)

                                    #QUITA CREDITOS
                                    bot.send_chat_action(message.chat.id, "upload_photo")


                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)



                                    hfirst_name = message.from_user.first_name
                                    hlast_name = message.from_user.last_name
                                    huserid = message.from_user.id
                                    getuser = message.from_user.username


                                    #busqueda = consulta_si_exite_el_id(user_id)

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"
                
                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/dni"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                    bot.send_photo(chat_id=message.chat.id, photo=foto,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - RENIEC Nº1 ONLINE</b>\n\n"
                                                                f"<b>• DNI</b> ➟ <code>{nuDni}</code>\n"
                                                                f"<b>• NOMBRE</b> ➟ <code>{preNombres}</code>\n"
                                                                f"<b>• APELLIDO PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                f"<b>• APELLIDO MATERNO</b> ➟ <code>{apeMaterno}</code>\n"
                                                                f"<b>• SEXO</b> ➟ <code>{sexo}</code>\n\n"
                                                                
                                                                f"NACIMIENTO 〔📅〕\n\n"

                                                                f"<b>• FECHA NACIMIENTO</b> ➟ <code>{fecha_nacimiento}</code>\n"
                                                                f"<b>• EDAD</b> ➟ <code>{edad}</code>\n"
                                                                f"<b>• DEPARTAMENTO</b> ➟ <code>{departamento}</code>\n"
                                                                f"<b>• PROVINCIA</b> ➟ <code>{provincia}</code>\n"
                                                                f"<b>• DISTRITO</b> ➟ <code>{distrito}</code>\n\n"

                                                                f"INFORMACION 〔💁‍♂️〕\n\n"

                                                                f"<b>• GRADO INSTRUCCION</b> ➟ <code>{grado_instituto}</code>\n"
                                                                f"<b>• ESTADO CIVIL</b> ➟ <code>{estado_civil}</code>\n"
                                                                f"<b>• ESTATURA</b> ➟ <code>{estatura}</code>\n"
                                                                f"<b>• FECHA INSCRIPCION</b> ➟ <code>{fecha_incricion}</code>\n"
                                                                f"<b>• FECHA EMISION</b> ➟ <code>{fecha_emision}</code>\n"
                                                                f"<b>• FECHA CADUCIDAD</b> ➟ <code>{fecha_caducida}</code>\n"
                                                                f"<b>• FECHA FALLECIMIENTO</b> ➟ <code>{feFallecimiento}</code>\n"                                                                
                                                                f"<b>• RESTRICCION</b> ➟ <code>{restrincion}</code>\n\n"

                                                                f"PADRES 〔👨‍👩‍👦‍👦〕\n\n"

                                                                f"<b>• DNI</b> ➟ <code>{dniPadre}</code>\n"
                                                                f"<b>• PADRE</b> ➟ <code>{padre}</code>\n\n"

                                                                f"<b>• DNI</b> ➟ <code>{dniMadre}</code>\n"
                                                                f"<b>• MADRE</b> ➟ <code>{madre}</code>\n\n"

                                                                f"UBICACION 〔📍〕\n\n"

                                                                f"<b>• DEPARTAMENTO</b> ➟ <code>{departamento1}</code>\n"
                                                                f"<b>• PROVINCIA</b> ➟ <code>{provincia1}</code>\n"
                                                                f"<b>• DISTRITO</b> ➟ <code>{distrito1}</code>\n"
                                                                f"<b>• DIRECCION</b> ➟ <code>{direcion}</code>\n\n"

                                                                f"〔🔅〕UBIGEO\n\n"

                                                                f"<b>• UBIGEO RENIEC</b> ➟ <code>{UbigeoReniec}</code>\n"
                                                                f"<b>• UBIGEO INEI</b> ➟ <code>{UbigeoInei}</code>\n"
                                                                f"<b>• UBIGEO GENERAL</b> ➟<code>{UbigeoSunat}</code>\n\n"

                                                                
                                                                f"<b>💰 Credits : </b> <code>{valor_cred}</code>\n"
                                                                f"<b>🔥 Rango : </b> {plan}\n"
                                                                f"<b>🎖 Solicitado Por:</b>  <a href='tg://user?id={huserid}'>{usernombre}</a>"
                                        ,parse_mode="html",reply_to_message_id=message.message_id)

                                    
                                    ruta_imagen = "FOTOS_RE/foto1.jpg"


                                    if os.path.exists(ruta_imagen):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen)
                                        print(f"Archivo {ruta_imagen} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen} no existe.")




                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                #Mensaje de error
                                error_message = f"📢 ¡Ups! El servicio de RENIEC no está disponible  prueba otro comando  con /cmds.⚠️ "

                                # Enviar mensaje de error al chat de Telegram
                                bot.reply_to(message, error_message, parse_mode="html")

                        else:



                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/dni] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/dni 44444444]", parse_mode="html")
                else:



                    markup1 = types.InlineKeyboardMarkup(row_width= 3)
                    a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                    markup1.add(a1)



                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")




        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")







###################################################################################################################################



@bot.message_handler(commands=["dnif","DNIF"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/dnif 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [DNI] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 3



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("CONSULTNADO DNIF")


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                        
                                    UbigeoInei = respuesta["UbigeoInei"]
                                    UbigeoReniec = respuesta["UbigeoReniec"]
                                    UbigeoSunat = respuesta['UbigeoSunat']

                                    # Leer el JSON desde el archivo




                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)








                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))



                                    foto_codificada = respuesta["Hizquierda"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos2.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    
                                    foto_codificada = respuesta["Hderecha"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos3.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))


                                    

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"
                
                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/dnif"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                    media_group = []
                                    text = (f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - RENIEC Nº1 ONLINE</b>\n\n"
                                            f"<b>• DNI</b> ➟ <code>{nuDni}</code>\n"
                                            f"<b>• NOMBRE</b> ➟ <code>{preNombres}</code>\n"
                                            f"<b>• APELLIDO PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                            f"<b>• APELLIDO MATERNO</b> ➟ <code>{apeMaterno}</code>\n"
                                            f"<b>• SEXO</b> ➟ <code>{sexo}</code>\n\n"
                                                                
                                            f"NACIMIENTO 〔📅〕\n\n"

                                            f"<b>• FECHA NACIMIENTO</b> ➟ <code>{fecha_nacimiento}</code>\n"
                                            f"<b>• EDAD</b> ➟ <code>{edad}</code>\n"
                                            f"<b>• DEPARTAMENTO</b> ➟ <code>{departamento}</code>\n"
                                            f"<b>• PROVINCIA</b> ➟ <code>{provincia}</code>\n"
                                            f"<b>• DISTRITO</b> ➟ <code>{distrito}</code>\n\n"

                                            f"INFORMACION 〔💁‍♂️〕\n\n"

                                            f"<b>• GRADO INSTRUCCION</b> ➟ <code>{grado_instituto}</code>\n"
                                            f"<b>• ESTADO CIVIL</b> ➟ <code>{estado_civil}</code>\n"
                                            f"<b>• ESTATURA</b> ➟ <code>{estatura}</code>\n"
                                            f"<b>• FECHA INSCRIPCION</b> ➟ <code>{fecha_incricion}</code>\n"
                                            f"<b>• FECHA EMISION</b> ➟ <code>{fecha_emision}</code>\n"
                                            f"<b>• FECHA CADUCIDAD</b> ➟ <code>{fecha_caducida}</code>\n"
                                            f"<b>• FECHA FALLECIMIENTO</b> ➟ <code>{feFallecimiento}</code>\n"                                            
                                            f"<b>• RESTRICCION</b> ➟ <code>{restrincion}</code>\n\n"

                                            f"PADRES 〔👨‍👩‍👦‍👦〕\n\n"

                                            

                                            f"<b>• DNI</b> ➟ <code></code>\n"
                                            f"<b>• PADRE</b> ➟ <code>{padre}</code>\n\n"

                                            f"<b>• DNI</b> ➟ <code></code>\n"
                                            f"<b>• MADRE</b> ➟ <code>{madre}</code>\n\n"

                                            f"UBICACION 〔📍〕\n\n"

                                            f"<b>• DEPARTAMENTO</b> ➟ <code>{departamento1}</code>\n"
                                            f"<b>• PROVINCIA</b> ➟ <code>{provincia1}</code>\n"
                                            f"<b>• DISTRITO</b> ➟ <code>{distrito1}</code>\n"
                                            f"<b>• DIRECCION</b> ➟ <code>{direcion}</code>\n\n"

                                            f"UBIGEO 〔📍〕\n\n"

                                            f"<b>• UBIGEO RENIEC</b> ➟ <code>{UbigeoReniec}</code>\n"
                                            f"<b>• UBIGEO INEI</b> ➟ <code>{UbigeoInei}</code>\n"
                                            f"<b>• UBIGEO GENERAL</b> ➟<code>{UbigeoSunat}</code>\n\n"


                                            
                                            f"<b>💰 Credits : </b> <code>{valor_cred}</code>\n"
                                            f"<b>🔥 Rango : </b> {plan}\n"
                                            f"<b>🎖 Solicitado Por:</b>  <a href='tg://user?id={huserid}'>{usernombre}</a>"
                                    )


                                    for num in range(4):
                                        media_group.append(InputMediaPhoto(open(f'FOTOS_RE/fotos%d.jpg' % num, 'rb'),caption = text if num == 0 else '', parse_mode="html"))

                    

                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)




                                    bot.send_chat_action(message.chat.id, "upload_photo")
                                    #bot.send_media_group(message.chat.id, media=media_group)
                                    bot.send_media_group(chat_id=message.chat.id, media=media_group,reply_to_message_id=message.message_id)


                                    ruta_imagen0 = "FOTOS_RE/fotos0.jpg"
                                    ruta_imagen1 = "FOTOS_RE/fotos1.jpg"
                                    ruta_imagen2 = "FOTOS_RE/fotos2.jpg"
                                    ruta_imagen3 = "FOTOS_RE/fotos3.jpg"


                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        os.remove(ruta_imagen3)
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")





                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                # Mensaje de error
                                error_message = f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO"

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.reply_to(message, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/dnif] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/dnif 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")






###################################################################################################################################


@bot.message_handler(commands=["c4tr","C4TR"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/c4tr 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [C4TR] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)


                    drgon = int(creditos) - 5

                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:


                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"



                            response = requests.get(url)
                            print(response)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta["nuDni"]
                                    apePaterno = respuesta["apePaterno"]
                                    apeMaterno = respuesta["apeMaterno"]
                                    preNombres = respuesta["preNombres"]

                                    sexo = respuesta["sexo"]

                                    fecha_nacimiento = respuesta["feNacimiento"]


                                    estado_civil = respuesta["estadoCivil"]
                                    grado_instituto = respuesta["gradoInstruccion"]
                                    estatura = respuesta["estatura"]
                                    fecha_incricion = respuesta["feInscripcion"]

                                    fecha_caducida = respuesta["feCaducidad"]

                                    direcion = respuesta["desDireccion"]
                                    UbigeoInei = "000"
                                    UbigeoReniec ="000"



                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))






                                    imagen_fondo = Image.open(f'C4TR/certificado_inscripcio_HD.jpg')

                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni1}0.jpg')


                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (844,1200) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)


                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (840, 2550) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni1}1.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (1298,400) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)


                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (1900, 2850) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)


                                    dibujar = ImageDraw.Draw(imagen_fondo)

                                    #SOLICITUD N

                                    texto1 = f"100595"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1000, 1080)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #DNI
                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (800, 1390)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)                    



                                    #NOMBRE
                                    texto1 = f"{preNombres} {apePaterno} {apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (830, 1470)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #NACIMIENTO



                                    texto1 = f"{fecha_nacimiento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 1610)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #SEXO

                                    texto1 = f"{sexo}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 1690)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #ESTADO CIVIL

                                    texto1 = f"{estado_civil}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 1770)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #FECHA DE INSCRICION

                                    texto1 = f"{fecha_incricion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 1850)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)






                                    #UBIGEO DOMICILIO

                                    texto1 = f"{UbigeoReniec}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 1925)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #DOMICILIO

                                    texto1 = f"{direcion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 2000)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #FECHA DE CADUCIDA

                                    texto1 = f"{fecha_caducida}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 2080)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #RESOLCUION

                                    texto1 = f"**"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 2150)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)










                                    #FECHA DE RESTRINCION

                                    texto1 = f"**"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1120, 2270)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #ESTATURA

                                    texto1 = f"{estatura} M"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (2190, 1610)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #GRAODO DE INSTITUCION 

                                    texto1 = f"{grado_instituto}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (2190, 1690)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)






                                    #DOC SUSTENTO 

                                    texto1 = f"**"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (2190, 1770)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #DOC UBIGEO 

                                    texto1 = f"{UbigeoInei}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (2190, 1850)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    import datetime
                                    # Obtener la fecha y hora actual
                                    fecha_actual = datetime.now()

                                    # Obtener el número del mes actual
                                    mes_actual = fecha_actual.month

                                    # Obtener el nombre del mes actual
                                    nombres_meses = {
                                        1: "enero",
                                        2: "febrero",
                                        3: "marzo",
                                        4: "abril",
                                        5: "mayo",
                                        6: "junio",
                                        7: "julio",
                                        8: "agosto",
                                        9: "septiembre",
                                        10: "octubre",
                                        11: "noviembre",
                                        12: "diciembre"
                                    }
                                    nombre_mes_actual = nombres_meses.get(mes_actual)

                                    texto1 = f"Expedido en Reniec a los 3 dias del mes de {nombre_mes_actual} del 2024"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (560, 4020)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    # EXPIDE
                                    texto1 = f"{preNombres} {apePaterno} {apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (720, 4320)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    texto1 = f"https://serviciosportal.reniec.gob.pe/verifiaciongr"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5310)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    texto1 = f"85114.879751.500138"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5380)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 49)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)







                                    texto1 = f"1 de 1"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5460)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 49)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    texto1 = f"{preNombres} {apePaterno} {apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5530)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 49)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5610)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 49)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)






                                    # Obtener la fecha actual
                                    fecha_actual = datetime.date.today()

                                    # Retroceder 14 días
                                    fecha_retrocedida = fecha_actual - datetime.timedelta(days=3)






                                    hora_actualPM = datetime.now().strftime("%I:%M:%S %p")









                                    texto1 = f"{fecha_retrocedida} {hora_actualPM}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (910, 5685)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 49)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)










                                    # Guarda la imagen con el texto agregado
                                    imagen_fondo.save(f'C4TR/{dni1}.jpg')




                                    # Cargar la imagen
                                    img = Image.open(f'C4TR/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"C4TR/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'C4TR/{dni1}.jpg', 0, 0)

                                    # Guardar el archivo PDF
                                    pdf.save()

                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"



                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)





                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"
                
                                    else:
                                        valor_cred = drgon


                                    #Servicio = "RENIEC"
                                    #Comando = "/c4tr"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'C4TR/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] FICHA C4TR </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)










                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"FOTOS_RE/{dni2}1.jpg"
                                    ruta_imagen2 = F"C4TR/{dni1}.pdf"
                                    
                                    ruta_imagen4 = f"C4TR/{dni1}.jpg"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        
                                        os.remove(ruta_imagen4)                                        
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")









                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                # Mensaje de error
                                error_message = f"[📢] El servicio de RENIEC no está disponible en este momento."

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")
                                


                                
                                
                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/c4tr] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/c4tr 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")
                

                    
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")





###################################################################################################################################





@bot.message_handler(commands=["c4a","C4A"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/c4a 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [C4a] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5

                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                        

                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }



                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                                    #UbigeoInei = "000"
                                    #UbigeoReniec = "000"

                                    UbigeoInei = respuesta["UbigeoInei"]
                                    UbigeoReniec = respuesta["UbigeoReniec"]
                                    #UbigeoSunat = respuesta['UbigeoSunat']






                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))



                                    foto_codificada = respuesta["Hizquierda"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}2.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    
                                    foto_codificada = respuesta["Hderecha"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}3.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))













                                    # Abre ambas imágenes
                                    imagen_fondo = Image.open(f'C4/c4.jpg')
                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}0.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,200) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 255) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)

                                    #firma


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}1.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (220,100) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (595, 530) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)


                                    #huella derecha




                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}3.jpg')
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,180) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)
                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 680) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    #huella izquierda


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}2.jpg')                                    
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,180) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 910) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    # Crea un objeto ImageDraw para dibujar sobre la imagen
                                    dibujar = ImageDraw.Draw(imagen_fondo)

                                    #dni
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 222)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 16)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #PRIMER APELLIDO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apePaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 252)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #SEGUNDO APELLIDO 
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 281)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #PRENOMBRES
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 312)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #GENERO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{sexo}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 342)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)






                                    #FECHA NACIMIENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_nacimiento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 421)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #DEPARTAMENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 451)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #PROVINCIA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 478)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 505)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #GRADO DE INTRUCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{grado_instituto}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 560)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #ESTADO CIVIL
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estado_civil}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 588)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #ESTATURA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estatura}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 616)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #FECHA DE INSCRIPCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_incricion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 646)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)






                                    #FECHA DE EMICION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_emision}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 678)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #FECHA DE CADUCIDA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_caducida}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 708)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #NOMBRE DEL PADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{padre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 763)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #NOMBRE DEL MADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{madre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 793)

                                    #Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                    #RESTRINCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{restrincion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 823)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)







                                    #DEPARTAMENTO1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 910)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #PROVINCIA1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 940)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 970)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)







                                    texto1 = f"{direcion}"

                                    longitud_linea = 30  # Define la longitud deseada de la línea
                                        
                                    lineas = []
                                    palabras = texto1.split()
                                    linea_actual = ""

                                    for palabra in palabras:
                                        if len(linea_actual) + len(palabra) + 1 <= longitud_linea:
                                            if linea_actual:
                                                linea_actual += " "
                                            linea_actual += palabra
                                        else:
                                            lineas.append(linea_actual)
                                            linea_actual = palabra

                                    if linea_actual:
                                        lineas.append(linea_actual)

                                    texto_formateado = "\n".join(lineas)
                                    #print(texto_formateado)
                                    #DIRECCION
                                    # Define la ubicación y el texto a agregar
                                    texto2 = f"{texto_formateado}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 1005)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto2, fill=(255, 255, 255), font=fuente1)

















                                    # Guarda la imagen con el texto agregado
                                    imagen_fondo.save(f'C4/{dni1}.jpg')



                                    "segundo"
                                    # Cargamos la imagen

                    

                                    # Cargar la imagen
                                    img = Image.open(f'C4/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"C4/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'C4/{dni1}.jpg', 0, 0)

                                    # Guardar el archivo PDF
                                    pdf.save()


                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)






                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/c4"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                    #thumbnail sirve enviar el pdf con foto 

                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'C4/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] FICHA C4a </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)


                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"FOTOS_RE/{dni2}1.jpg"
                                    ruta_imagen2 = f"FOTOS_RE/{dni2}2.jpg"
                                    ruta_imagen3 = f"FOTOS_RE/{dni2}3.jpg"
                                    ruta_imagen4 = f"C4/{dni1}.jpg"
                                    ruta_imagen5 = f"C4/{dni1}.pdf"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        os.remove(ruta_imagen3)
                                        os.remove(ruta_imagen4)
                                        os.remove(ruta_imagen5)                                                                                  
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")









                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                # Mensaje de error
                                error_message = f"[📢] El servicio de RENIEC no está disponible en este momentos. "

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/c4] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/c4 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")






###################################################################################################################################




@bot.message_handler(commands=["c4","C4"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/c4 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [C4] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    drgon = int(creditos) - 5


                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                        

                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("C4A")


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                        
                                    #UbigeoInei = respuesta["UbigeoInei"]
                                    #  UbigeoReniec = respuesta["UbigeoReniec"]


                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))



                                    foto_codificada = respuesta["Hizquierda"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}2.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    
                                    foto_codificada = respuesta["Hderecha"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}3.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))




                                    # Abre ambas imágenes
                                    imagen_fondo = Image.open(f'C4A/C4_AZUL_NUEVO.jpg')
                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}0.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (900,1050) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (3250, 1020) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)

                                    #firma


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}1.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (1220,450) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (3070, 2300) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)


                                    #huella derecha




                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}3.jpg')
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (720,910) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)
                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (3310, 2960) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    #huella izquierda


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}2.jpg')                                    
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (720,910) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (3310, 4050) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    # Crea un objeto ImageDraw para dibujar sobre la imagen
                                    dibujar = ImageDraw.Draw(imagen_fondo)

                                    #dni
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1075)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 80)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #PRIMER APELLIDO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apePaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1220)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #SEGUNDO APELLIDO 
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1360)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #PRENOMBRES
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1530)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #GENERO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{sexo}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1665)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)






                                    #FECHA NACIMIENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_nacimiento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2055)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #DEPARTAMENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2199)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #PROVINCIA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2340)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2475)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #GRADO DE INTRUCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{grado_instituto}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2740)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    #ESTADO CIVIL
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estado_civil}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 2880)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #ESTATURA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estatura}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3010)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #FECHA DE INSCRIPCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_incricion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3160)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)






                                    #FECHA DE EMICION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_emision}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3320)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #FECHA DE CADUCIDA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_caducida}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3460)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #NOMBRE DEL PADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{padre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3735)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                    #NOMBRE DEL MADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{madre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 3880)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                    #RESTRINCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{restrincion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 4025)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)







                                    #DEPARTAMENTO1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 4445)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #PROVINCIA1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 4590)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 4745)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                    texto1 = f"{direcion}"

                                    longitud_linea = 30  # Define la longitud deseada de la línea
                                        
                                    lineas = []
                                    palabras = texto1.split()
                                    linea_actual = ""

                                    for palabra in palabras:
                                        if len(linea_actual) + len(palabra) + 1 <= longitud_linea:
                                            if linea_actual:
                                                linea_actual += " "
                                            linea_actual += palabra
                                        else:
                                            lineas.append(linea_actual)
                                            linea_actual = palabra

                                    if linea_actual:
                                        lineas.append(linea_actual)

                                    texto_formateado = "\n".join(lineas)

                                    #DIRECCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{texto_formateado}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 4920)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                    # Guarda la imagen con el texto agregado
                                    imagen_fondo.save(f'C4A/{dni1}.jpg')

                                    # Cargar la imagen
                                    img = Image.open(f'C4A/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"C4A/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'C4A/{dni1}.jpg', 0, 0)



                                    pdf.save()

                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/c4a"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'C4A/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] FICHA AZUL C4</b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                    
                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"FOTOS_RE/{dni2}1.jpg"
                                    ruta_imagen2 = f"FOTOS_RE/{dni2}2.jpg"
                                    ruta_imagen3 = f"FOTOS_RE/{dni2}3.jpg"
                                    ruta_imagen4 = f"C4A/{dni1}.jpg"
                                    ruta_imagen5 = f"C4A/{dni1}.pdf"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        os.remove(ruta_imagen3)
                                        os.remove(ruta_imagen4)
                                        os.remove(ruta_imagen5)                                                                                  
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")


                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/c4a] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/c4a 44444444]", parse_mode="html")

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")






###################################################################################################################################





@bot.message_handler(commands=["c4b","C4B"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/c4b 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [C4] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5
                    
                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                        

                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                        
                                    #UbigeoInei = respuesta["UbigeoInei"]
                                    #  UbigeoReniec = respuesta["UbigeoReniec"]





                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))



                                    foto_codificada = respuesta["Hizquierda"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}2.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    
                                    foto_codificada = respuesta["Hderecha"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}3.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))









                                    # Abre ambas imágenes
                                    imagen_fondo = Image.open("C4B/Ficha_reniec.jpg").convert("RGBA")
                                    imagen_superpuesta = Image.open(f"FOTOS_RE/{dni2}0.jpg").convert("RGBA")


                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (350, 450)  # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    posicion = (1560, 540)

                                    # Superponer la imagen de la firma redimensionada en la imagen base
                                    imagen_fondo.paste(imagen_superpuesta, posicion, mask=imagen_superpuesta)

                                    #FIRMA

                                    # Cargar la imagen con fondo transparente (firma)
                                    firma_transparente = Image.open(f'FOTOS_RE/{dni2}1.jpg').convert("RGBA")

                                    # Especificar el tamaño deseado para la firma
                                    nuevo_tamano = (300,290)

                                    imagen_superpuesta = firma_transparente.resize(nuevo_tamano)

                                    # Separar la imagen de la firma en sus componentes RGBA
                                    
                                    # Especificar la posición donde deseas superponer la firma en la imagen base
                                    posicion = (1590, 1190)

                                    # Superponer la imagen de la firma redimensionada en la imagen base
                                    imagen_fondo.paste(imagen_superpuesta, posicion, mask=imagen_superpuesta)



                                    #HUELLA IZQUIERDA

                                    # Cargar la imagen con fondo transparente (firma)
                                    firma_transparente = Image.open(f'FOTOS_RE/{dni2}2.jpg').convert("RGBA")

                                    # Especificar el tamaño deseado para la firma
                                    nuevo_tamano = (300,290)

                                    # Redimensionar la imagen de la firma al nuevo tamaño
                                    imagen_superpuesta = firma_transparente.resize(nuevo_tamano)

                                    # Especificar la posición donde deseas superponer la firma en la imagen base
                                    posicion = (1590, 1600)
                                    

                                    # Superponer la imagen de la firma redimensionada en la imagen base
                                    imagen_fondo.paste(imagen_superpuesta, posicion, mask=imagen_superpuesta)




                                    #HUELLA DERECHA

                                    # Cargar la imagen con fondo transparente (firma)
                                    firma_transparente = Image.open(f'FOTOS_RE/{dni2}3.jpg').convert("RGBA")

                                    # Especificar el tamaño deseado para la firma
                                    nuevo_tamano = (300,290)

                                    # Redimensionar la imagen de la firma al nuevo tamaño
                                    imagen_superpuesta = firma_transparente.resize(nuevo_tamano)

                                    # Especificar la posición donde deseas superponer la firma en la imagen base
                                    posicion = (1590, 2200)

                                    

                                    # Superponer la imagen de la firma redimensionada en la imagen base
                                    imagen_fondo.paste(imagen_superpuesta, posicion, mask=imagen_superpuesta)


                                    #######################################################################
                                    dibujar = ImageDraw.Draw(imagen_fondo)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{nuDni}"
                                    ubicacion1 = (950, 480)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apePaterno}"
                                    ubicacion1 = (950, 535)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apeMaterno}"
                                    ubicacion1 = (950, 590)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{preNombres}"
                                    ubicacion1 = (950, 645)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{sexo}"
                                    ubicacion1 = (950, 695)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_nacimiento}"
                                    ubicacion1 = (950, 750)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # DEPARTAMIENTO DE NACMIENTO 
                                    texto1 = f"{departamento}"
                                    ubicacion1 = (950, 820)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    # PROVINCIA DE NACMIENTO 
                                    texto1 = f"{provincia}"
                                    ubicacion1 = (950, 885)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # DISTRITO DE NACMIENTO 
                                    texto1 = f"{distrito}"
                                    ubicacion1 = (950, 935)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    # GRADO 
                                    texto1 = f"{grado_instituto}"
                                    ubicacion1 = (950, 993)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    # GRADO 
                                    texto1 = f"{estado_civil}"
                                    ubicacion1 = (950, 1050)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    # STATURA 
                                    texto1 = f"{estatura}"
                                    ubicacion1 = (950, 1105)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # FECHA INCRIPCIPN 
                                    texto1 = f"{fecha_incricion}"
                                    ubicacion1 = (950, 1160)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # NOMBRE  DEL PADRE
                                    texto1 = f"{padre}"
                                    ubicacion1 = (950, 1215)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # NOMBRE  DEL MADRE
                                    texto1 = f"{madre}"
                                    ubicacion1 = (950, 1270)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    # FECHA EMISION
                                    texto1 = f"{fecha_emision}"
                                    ubicacion1 = (950, 1320)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    # RESTRINVIONES 
                                    texto1 = f"{restrincion}"
                                    ubicacion1 = (950, 1375)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    # DEPARTAMENTO DE DOMICILIO
                                    texto1 = f"{departamento1}"
                                    ubicacion1 = (950, 1428)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    # PROVINCIA DE DOMICILIO
                                    texto1 = f"{provincia1}"
                                    ubicacion1 = (950, 1485)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    # DISTRITO DE DOMICILIO
                                    texto1 = f"{distrito1}"
                                    ubicacion1 = (950, 1537)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    texto1 = f"{direcion}"

                                    longitud_linea = 30  # Define la longitud deseada de la línea
                                        
                                    lineas = []
                                    palabras = texto1.split()
                                    linea_actual = ""

                                    for palabra in palabras:
                                        if len(linea_actual) + len(palabra) + 1 <= longitud_linea:
                                            if linea_actual:
                                                linea_actual += " "
                                            linea_actual += palabra
                                        else:
                                            lineas.append(linea_actual)
                                            linea_actual = palabra

                                    if linea_actual:
                                        lineas.append(linea_actual)

                                    texto_formateado = "\n".join(lineas)




                                    # DIRRECION
                                    texto1 = f"{texto_formateado}"
                                    ubicacion1 = (950, 1590)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # FECHA  DE CADUCIDA FINAL
                                    texto1 = f"{fecha_caducida}"
                                    ubicacion1 = (950, 1692)  # x = alcostado  Y= arriba abajo
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 33)
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Guardar la imagen resultante
                                    imagen_fondo.save(f"C4B/{dni1}.png")


                                    




                                    # Cargar la imagen
                                    img = Image.open(f'C4B/{dni1}.png')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"C4B/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'C4B/{dni1}.png', 0, 0)



                                    pdf.save()

                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/c4b"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'C4B/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] FICHA BLANCA C4B</b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)

                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"FOTOS_RE/{dni2}1.jpg"
                                    ruta_imagen2 = f"FOTOS_RE/{dni2}2.jpg"
                                    ruta_imagen3 = f"FOTOS_RE/{dni2}3.jpg"
                                    ruta_imagen4 = f"C4B/{dni1}.png"
                                    ruta_imagen5 = f"C4B/{dni1}.pdf"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        os.remove(ruta_imagen3)
                                        os.remove(ruta_imagen4)
                                        os.remove(ruta_imagen5)                                                                                  
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")



                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                # Mensaje de error
                                error_message = f"[📢] ¡Ups! El servicio de RENIEC no está disponible en este momento."

                                # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/c4b] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/c4b 44444444]", parse_mode="html")
                else:
                    
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")
                
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")








###################################################################################################################################


@bot.message_handler(commands=["c4c","C4c"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/c4c 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [C4] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5
                    

                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                        

                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("hacienod l consulta ")


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 

                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")


                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta.get("nuDni","")
                                    apePaterno = respuesta.get("apePaterno","")
                                    apeMaterno = respuesta.get("apeMaterno","")
                                    preNombres = respuesta.get("preNombres","")
                                    edad = respuesta.get("nuEdad","")
                                    sexo = respuesta.get("sexo","")

                                    fecha_nacimiento = respuesta.get("feNacimiento","")
                                    departamento = respuesta.get("departamento","")
                                    provincia = respuesta.get("provincia","")
                                    distrito = respuesta.get("distrito","")

                                    estado_civil = respuesta.get("estadoCivil","")
                                    grado_instituto = respuesta.get("gradoInstruccion","")
                                    estatura = respuesta.get("estatura","")
                                    fecha_incricion = respuesta.get("feInscripcion","")
                                    fecha_emision = respuesta.get("feEmision","")
                                    fecha_caducida = respuesta.get("feCaducidad","")
                                    restrincion = respuesta.get("deRestriccion","")
                                    dniPadre = respuesta.get("nuDocPadre","")
                                    dniMadre = respuesta.get("nuDocMadre","")

                                    
                                    padre = respuesta.get("nomPadre","")
                                    madre = respuesta.get("nomMadre","")

                                    departamento1 = respuesta.get("depaDireccion","")
                                    provincia1 = respuesta.get("provDireccion","")
                                    distrito1 = respuesta.get("distDireccion","")
                                    direcion = respuesta.get("desDireccion","")
                                    feFallecimiento = respuesta.get("feFallecimiento","")
                                    #UbigeoInei = "000"
                                    #UbigeoReniec = "000"

                                    UbigeoInei = respuesta["UbigeoInei"]
                                    UbigeoReniec = respuesta["UbigeoReniec"]
                                    #UbigeoSunat = respuesta['UbigeoSunat']






                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))



                                    foto_codificada = respuesta["Hizquierda"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}2.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    
                                    foto_codificada = respuesta["Hderecha"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}3.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))













                                    # Abre ambas imágenes
                                    imagen_fondo = Image.open(f'C4C/c4blan.jpg')
                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}0.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,200) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 255) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)

                                    #firma


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}1.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (220,100) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (595, 530) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)


                                    #huella derecha




                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}3.jpg')
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,180) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)
                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 680) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    #huella izquierda


                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni2}2.jpg')                                    
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (150,180) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (630, 910) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    # Crea un objeto ImageDraw para dibujar sobre la imagen
                                    dibujar = ImageDraw.Draw(imagen_fondo)

                                    #dni
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 222)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 16)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #PRIMER APELLIDO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apePaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 252)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #SEGUNDO APELLIDO 
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 281)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #PRENOMBRES
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 312)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #GENERO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{sexo}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 342)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)






                                    #FECHA NACIMIENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_nacimiento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 421)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #DEPARTAMENTO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 451)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #PROVINCIA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 478)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 505)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #GRADO DE INTRUCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{grado_instituto}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 560)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #ESTADO CIVIL
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estado_civil}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 588)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #ESTATURA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{estatura}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 616)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #FECHA DE INSCRIPCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_incricion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 646)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)






                                    #FECHA DE EMICION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_emision}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 678)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #FECHA DE CADUCIDA
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_caducida}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 708)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #NOMBRE DEL PADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{padre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 763)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #NOMBRE DEL MADRE
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{madre}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 793)

                                    #Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #RESTRINCION
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{restrincion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 823)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)







                                    #DEPARTAMENTO1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{departamento1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 910)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                    #PROVINCIA1
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{provincia1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 940)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #DISTRITO
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{distrito1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 970)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    texto1 = f"{direcion}"
                                    longitud_linea = 30  # Define la longitud deseada de la línea
                                    lineas = []
                                    palabras = texto1.split()
                                    linea_actual = ""

                                    for palabra in palabras:
                                        if len(linea_actual) + len(palabra) + 1 <= longitud_linea:
                                            if linea_actual:
                                                linea_actual += " "
                                            linea_actual += palabra
                                        else:
                                            lineas.append(linea_actual)
                                            linea_actual = palabra

                                    if linea_actual:
                                        lineas.append(linea_actual)

                                    texto_formateado = "\n".join(lineas)
                                    print(texto_formateado)
                                    #DIRECCION
                                    # Define la ubicación y el texto a agregar
                                    texto2 = f"{texto_formateado}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (290, 1005)
                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 15)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto2, fill=(0, 0, 0), font=fuente1)




















                                    # Guarda la imagen con el texto agregado
                                    imagen_fondo.save(f'C4C/{dni1}.jpg')



                                    "segundo"
                                    # Cargamos la imagen

                    

                                    # Cargar la imagen
                                    img = Image.open(f'C4C/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"C4C/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'C4C/{dni1}.jpg', 0, 0)

                                    # Guardar el archivo PDF
                                    pdf.save()



                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    #thumbnail sirve enviar el pdf con foto 



                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC"
                                    #Comando = "/c4c"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'C4C/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] FICHA BLANCA C4C</b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"FOTOS_RE/{dni2}1.jpg"
                                    ruta_imagen2 = f"FOTOS_RE/{dni2}2.jpg"
                                    ruta_imagen3 = f"FOTOS_RE/{dni2}3.jpg"
                                    ruta_imagen4 = f"C4C/{dni1}.jpg"
                                    ruta_imagen5 = f"C4C/{dni1}.pdf"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                        os.remove(ruta_imagen3)
                                        os.remove(ruta_imagen4)
                                        os.remove(ruta_imagen5)                                                                                  
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")

                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                # Mensaje de error
                                error_message = f"[📢] ¡Ups! El servicio de RENIEC no está disponible en este momento."

                                # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/c4c] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/c4c 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




###################################################################################################################################




comandos_nm = {}
@bot.message_handler(commands=["nm","NM"])
def cmd_dni(message):

    user_id = message.from_user.id

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id

    comandos_nm[user_id] = "/nm"
    parts = dni1.split('|')
    
    if not dni1:
        texto = '<b>[❗️] Formatos Válidos :</b>\n\n'
        texto +=f'<code>/nm Nombre(s)|Paterno|Materno</code>\n'
        texto +=f'<code>/nm Wilfer,Alfredo|Gonzalo|Sanchez</code>\n'
        texto +=f'<code>/nm Wilfer|De+la+cruz|Sanchez</code>\n'
        texto +=f'<code>/nm Wilfer|Gonzalo|De+la+cruz</code>\n'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [NM] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    drgon = int(creditos) - 3


                    if drgon < 0:
                        markup1 = types.InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")


                    else:
                            
                        print(len(parts))



                        if len(parts) == 3:
                            try:


                                pre_nombres = parts[0].strip().replace(",", " ")
                                pre_nombres_minusculas = pre_nombres.lower()
                                print(pre_nombres)

                                try :
                                    ape_pat = parts[1].strip().replace("+", " ")
                                    print(ape_pat)
                                    ape_pat_minusculas = ape_pat.lower()
                                except IndexError:
                                    print("error de inxd")
                                    ape_pat_minusculas = ""
                            


                                try:
                                    ape_mat = parts[2].strip().replace("+", " ")
                                    ape_mat_minusculas = ape_mat.lower()
                                    print(ape_mat)
                                except  IndexError:
                                    print("error de inxd")
                                    ape_mat_minusculas = ""




                                message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {pre_nombres}", parse_mode="html")


                        
                        
                                url = f"http://161.132.48.93:5000/consultar_api?apePat={ape_pat_minusculas}&apeMat={ape_mat_minusculas}&prenombres={pre_nombres_minusculas}"#&edadMin={edad_min}&edadMax={edad_max}&depaNace=


                                headers = {
                                    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                                    "accept-language": "es-419,es;q=0.9",
                                    "cache-control": "max-age=0",
                                    "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                                    "sec-ch-ua-mobile": "?0",
                                    "sec-ch-ua-platform": "\"Windows\"",
                                    "sec-fetch-dest": "document",
                                    "sec-fetch-mode": "navigate",
                                    "sec-fetch-site": "none",
                                    "sec-fetch-user": "?1",
                                    "upgrade-insecure-requests": "1"
                                }
                            


                                response = requests.get(url, headers=headers)
                                print("SOLISITUD : ",response)
                                time.sleep(4)
                                #response = requests.get(url, headers=headers)
                                #print("SOLISITUD : ",response)
                        

                                if response.status_code == 200:
                                    data = response.json()


            
    
                                    respuesta = data['Resultados']
                                    print(respuesta)

                                    if respuesta == "no se encuentra registrados":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")
    
                                    elif respuesta == "Reniec OFF":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                    else:
                                        respuesta = data['Resultados']



                                        cantidad_elementos = len(respuesta)
                                        print(cantidad_elementos)
                                        if cantidad_elementos == 0:
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")
                                            return




                                        if cantidad_elementos <= 50:

                                            guardar = ""
                                            guardar1 = ""
                                            dnis = []

                                            contadores = 0
                                            keyboard = InlineKeyboardMarkup(row_width=2)
                                            buttons = []
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)     




                                            recipient_id = message.from_user.id
                                            consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                            if 5000 <= drgon <= 50000:
                                                valor_cred = "♾"

                                            else:
                                                valor_cred = drgon
    











                                
                                            for elemento in respuesta:

                                                dni = elemento['nuDni']
                                                dnis.append(dni)    
                                                nombre = elemento['preNombres']
                                                apePaterno = elemento['apePaterno']
                                                apeMaterno = elemento['apeMaterno']
                                                nuEdad = elemento['nuEdad']

                                                print(f"<b>DNI</b>: {dni}\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n")

                                        
                                                guardar  +=f"<b>DNI</b>: <code>{dni}</code>\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n"
                                                guardar1  +=f"DNI: {dni}\nEDAD: {nuEdad}\nNOMBRES: {nombre}\nAP PATERNO: {apePaterno}\nAP MATERNO: {apeMaterno}\n\n"

                                
                                                contador = guardar.count("DNI")
                                                button = InlineKeyboardButton(dni, callback_data=f"nombre_dni_{dni}")
                                                buttons.append(button)

                                                contadores += 1



                                                if contadores % 10 == 0 or contadores == len(respuesta):
                                                    # Enviar mensaje con los primeros 10 botones

                                                    ## Dividir los botones en filas de dos
                                                    for i in range(0, len(buttons), 3):
                                                        keyboard.row(*buttons[i:i + 3])

                                                    msg = bot.reply_to(message,f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → RENIEC NOMBRES\n\nEdad Min:\nEdad Max:\nDepartamento:\n\n{guardar}↞ Puedes visualizar la foto de una coincidencia antes de usar /dni ↠\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html", reply_markup=keyboard)

                                                    guardar = ""
                                                    
                                                    # Reiniciar teclado para los próximos 10 botones
                                                    keyboard = InlineKeyboardMarkup(row_width=3)
                                                    buttons = []

                                            if len(guardar) > 0:

                                                bot.reply_to(message,f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → RENIEC NOMBRES\n\nEdad Min:\nEdad Max:\nDepartamento:\n\n{guardar}↞ Puedes visualizar la foto de una coincidencia antes de usar /dni ↠\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html", reply_markup=keyboard)                                                                          
                            


                                        else:

                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            guardar1 =""


                                            for elemento in respuesta:

                                                dni = elemento['nuDni']

                                                nombre = elemento['preNombres']
                                                apePaterno = elemento['apePaterno']
                                                apeMaterno = elemento['apeMaterno']
                                                nuEdad = elemento['nuEdad']
        
                                                print(f"<b>DNI</b>: {dni}\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n")

                                        
                                        
                                                guardar1  +=f"DNI: {dni}\nEDAD: {nuEdad}\nNOMBRES: {nombre}\nAP PATERNO: {apePaterno}\nAP MATERNO: {apeMaterno}\n\n"




                                                contador = guardar1.count("DNI")













                                            with open("resultados.txt", "w") as archivo:
                                                # Escribir el contenido en el archivo
                                                archivo.write(guardar1)




                                            if 5000 <= drgon <= 50000:
                                                valor_cred = "♾"

                                            else:
                                                valor_cred = drgon
    


                                            recipient_id = message.from_user.id
                                            consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                    



                                            nombre_archivo = "resultados.txt"

                                            # Enviar el archivo al usuario
                                            bot.send_document(message.chat.id, open(nombre_archivo, "rb"),caption=f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - FILTRO - NOMBRES {contador}\n\nSe ha encontrado más nombres para {pre_nombres} - {ape_pat}.\nPara un mejor resultado, la lista de nombres se ha guardado en este archivo de texto.\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html",reply_to_message_id=message.message_id)       
    
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")


                            except IndexError:#IndexError

                        
                                error_message = f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda."
                                bot.reply_to(message, error_message, parse_mode="html")


                        elif len(parts) == 4:

                            try:


                                pre_nombres = parts[0].strip().replace(",", " ")
                                pre_nombres_minusculas = pre_nombres.lower()
                                print(pre_nombres)

                                try :
                                    ape_pat = parts[1].strip().replace("+", " ")
                                    print(ape_pat)
                                    ape_pat_minusculas = ape_pat.lower()
                                except IndexError:
                                    print("error de inxd")
                                    ape_pat_minusculas = ""
                            


                                try:
                                    ape_mat = parts[2].strip().replace("+", " ")
                                    ape_mat_minusculas = ape_mat.lower()
                                    print(ape_mat)
                                except  IndexError:
                                    print("error de inxd")
                                    ape_mat_minusculas = ""

                                try:
                                    filtroedad = parts[3].strip().replace(" - ", "-")

                                    
                                    parts0 = filtroedad.split('-')
                                    parts1  =  parts0[0]
                                    parts2  = parts0[1]
                                    parts1 = int(parts1)
                                    parts2 = int(parts2)


                                    
                                    print(parts0)
                                except  IndexError:
                                    print("error de inxd")
                                    ape_mat_minusculas = ""



                                message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {pre_nombres}", parse_mode="html")


                        
                        
                                url = f"http://161.132.48.93:5000/consultar_api?apePat={ape_pat_minusculas}&apeMat={ape_mat_minusculas}&prenombres={pre_nombres_minusculas}"#&edadMin={edad_min}&edadMax={edad_max}&depaNace=


                                headers = {
                                    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                                    "accept-language": "es-419,es;q=0.9",
                                    "cache-control": "max-age=0",
                                    "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                                    "sec-ch-ua-mobile": "?0",
                                    "sec-ch-ua-platform": "\"Windows\"",
                                    "sec-fetch-dest": "document",
                                    "sec-fetch-mode": "navigate",
                                    "sec-fetch-site": "none",
                                    "sec-fetch-user": "?1",
                                    "upgrade-insecure-requests": "1"
                                }
                            


                                response = requests.get(url, headers=headers)
                                print("SOLISITUD : ",response)
                                response = requests.get(url, headers=headers)
                                print("SOLISITUD : ",response)
                        

                        

                                if response.status_code == 200:
                                    data = response.json()




            
    
                                    respuesta = data['Resultados']
                                    print(respuesta)

                                    if respuesta == "no se encuentra registrados":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")
    
                                    elif respuesta == "Reniec OFF":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                    else:
                                        respuesta = data['Resultados']



                                        cantidad_elementos = len(respuesta)
                                        print(cantidad_elementos)
                                        if cantidad_elementos == 0:
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")
                                            return

                                        datos_filtrados = []
                                        # Filtrar los datos por edades entre 10 y 20
                                        for persona in respuesta:
                                            edad_persona = int(persona["nuEdad"])
                                            if parts1 <= edad_persona <= parts2:
                                                datos_filtrados.append(persona)


                                        cantidad_filtro = len(datos_filtrados)


                                        if cantidad_filtro <= 50:

                                            guardar = ""
                                            guardar1 = ""
                                            dnis = []

                                            contadores = 0
                                            keyboard = InlineKeyboardMarkup(row_width=2)
                                            buttons = []
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)     




                                            recipient_id = message.from_user.id
                                            consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                            if 5000 <= drgon <= 50000:
                                                valor_cred = "♾"

                                            else:
                                                valor_cred = drgon
    











                                
                                            for elemento in datos_filtrados:

                                                dni = elemento['nuDni']
                                                dnis.append(dni)    
                                                nombre = elemento['preNombres']
                                                apePaterno = elemento['apePaterno']
                                                apeMaterno = elemento['apeMaterno']
                                                nuEdad = elemento['nuEdad']

                                                print(f"<b>DNI</b>: {dni}\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n")

                                        
                                                guardar  +=f"<b>DNI</b>: <code>{dni}</code>\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n"
                                                guardar1  +=f"DNI: {dni}\nEDAD: {nuEdad}\nNOMBRES: {nombre}\nAP PATERNO: {apePaterno}\nAP MATERNO: {apeMaterno}\n\n"

                                
                                                contador = guardar.count("DNI")
                                                button = InlineKeyboardButton(dni, callback_data=f"nombre_dni_{dni}")
                                                buttons.append(button)

                                                contadores += 1



                                                if contadores % 10 == 0 or contadores == len(datos_filtrados):
                                                    # Enviar mensaje con los primeros 10 botones

                                                    ## Dividir los botones en filas de dos
                                                    for i in range(0, len(buttons), 3):
                                                        keyboard.row(*buttons[i:i + 3])

                                                    msg = bot.reply_to(message,f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → RENIEC NOMBRES\n\nEdad Min:\nEdad Max:\nDepartamento:\n\n{guardar}↞ Puedes visualizar la foto de una coincidencia antes de usar /dni ↠\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html", reply_markup=keyboard)

                                                    guardar = ""
                                                    
                                                    # Reiniciar teclado para los próximos 10 botones
                                                    keyboard = InlineKeyboardMarkup(row_width=3)
                                                    buttons = []

                                            if len(guardar) > 0:

                                                bot.reply_to(message,f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → RENIEC NOMBRES\n\nEdad Min:\nEdad Max:\nDepartamento:\n\n{guardar}↞ Puedes visualizar la foto de una coincidencia antes de usar /dni ↠\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html", reply_markup=keyboard)                                                                          
                            


                                        else:

                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            guardar1 =""


                                            for elemento in datos_filtrados:

                                                dni = elemento['nuDni']

                                                nombre = elemento['preNombres']
                                                apePaterno = elemento['apePaterno']
                                                apeMaterno = elemento['apeMaterno']
                                                nuEdad = elemento['nuEdad']
        
                                                print(f"<b>DNI</b>: {dni}\n<b>EDAD</b>: {nuEdad}\n<b>NOMBRES</b>: {nombre}\n<b>AP PATERNO</b>: {apePaterno}\n<b>AP MATERNO</b>: {apeMaterno}\n\n")

                                        
                                        
                                                guardar1  +=f"DNI: {dni}\nEDAD: {nuEdad}\nNOMBRES: {nombre}\nAP PATERNO: {apePaterno}\nAP MATERNO: {apeMaterno}\n\n"




                                                contador = guardar1.count("DNI")













                                            with open("resultados.txt", "w") as archivo:
                                                # Escribir el contenido en el archivo
                                                archivo.write(guardar1)




                                            if 5000 <= drgon <= 50000:
                                                valor_cred = "♾"

                                            else:
                                                valor_cred = drgon
    


                                            recipient_id = message.from_user.id
                                            consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                    



                                            nombre_archivo = "resultados.txt"

                                            # Enviar el archivo al usuario
                                            bot.send_document(message.chat.id, open(nombre_archivo, "rb"),caption=f"[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - FILTRO - NOMBRES {contador}\n\nSe ha encontrado más nombres para {pre_nombres} - {ape_pat}.\nPara un mejor resultado, la lista de nombres se ha guardado en este archivo de texto.\n\n💰<b>Credits :</b> <code>{valor_cred}</code>\n<b>🎖 Solicitado Por</b> <a href='tg://user?id={huserid}'>{usernombre}</a>",parse_mode="html",reply_to_message_id=message.message_id)       
    
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda.", parse_mode="html")


                            except IndexError:#IndexError

                        
                                error_message = f"[⚠️] No se encontraron resultados, recuerda no Utilizar tildes Y/O caracteres epeciales que podrian dificultar el filtro de busqueda."
                                bot.reply_to(message, error_message, parse_mode="html")






                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"

                    bot.reply_to(message,f"[❌] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")






        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


# Manejar las interacciones con los botones
@bot.callback_query_handler(func=lambda call: call.data.startswith("nombre_dni_"))
def handle_callback_query(call):
    # Obtener el ID del usuario que realizó la consulta
    user_id = call.from_user.id


    message_id = call.message.message_id
    # Verificar si el usuario ha ejecutado el comando "/hogar" antes de permitir la interacción con los botones
    if user_id in comandos_nm and comandos_nm[user_id] == "/nm":
        # El usuario ejecutó el comando "/hogar", permitir la interacción con los botones
        dni = call.data.split("_")[2]
        #bot.reply_to(call.message, f"Este es el DNI seleccionado: {dni}")






        url = f"http://161.132.48.93:5000/api/reniec_buscar?dni={dni}"


        headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "es-419,es;q=0.9",
            "cache-control": "max-age=0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1"
        }
        print("hacienod l consulta ")


        response = requests.get(url, headers=headers)
        print(response)
                        

        if response.status_code == 200:
            data = response.json()
    
            respuesta = data['Respuesta'][0]

            if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                
                bot.reply_to(call.message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

            elif respuesta == f"Reniec OFF":
                                    
                bot.reply_to(call.message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

            elif respuesta == f"ERROR EN LA RESPUESTA":
                
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

            elif respuesta == f"ERRO DEL SERVIDOR":
                
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


            elif respuesta == "dni cancelado":
                
                bot.reply_to(call.message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")

            else:
                respuesta = data['Respuesta'][0]



                foto_codificada = respuesta["foto"]



                # Guardar la imagen en un archivo con ruta dinámica
                dni2 = f"{dni}"  # Valor de ejemplo para dni1
                ruta_archivo = f"FOTOS_RE/foto1.jpg"  # Ruta y nombre de archivo con variable dni1
                with open(ruta_archivo, "wb") as archivo:
                    archivo.write(base64.b64decode(foto_codificada))







                nuDni = dni



                foto = open(f'FOTOS_RE/foto1.jpg', 'rb')


                #QUITA CREDITOS
                bot.send_chat_action(call.message.chat.id, "upload_photo")

                bot.send_photo(call.message.chat.id, foto,f"<b>DNI:</b> <code>{nuDni}</code>\n\n",parse_mode="html", reply_to_message_id=message_id)
                
                ruta_imagen0 = f"FOTOS_RE/foto1.jpg"

                if os.path.exists(ruta_imagen0):
                    # Eliminar el archivo

                    os.remove(ruta_imagen0)
                
                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")

                else:
                    print(f"El archivo {ruta_imagen0} no existe.")





    else:
        print(f"alvertencia {user_id}")
        # El usuario no ha ejecutado el comando "/hogar", informar que no tiene permiso para interactuar con los botones
        bot.answer_callback_query(call.id, text='No puedes usar esta opcion porque tu no ejecutastes este comando.', show_alert=True)
        




###################################################################################################################################








@bot.message_handler(commands=["dniv","DNIV"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/dniv 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [DNIVIRTUAL] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")



                            url = f"http://161.132.41.56:1500/procesar_dni?dni={dni1}"
                            response = requests.get(url)

                            if response.status_code == 200:
                                data = response.json()

                                frontal_base64= data.get('frontal_base64')
                                posterior_base64 = data.get('posterior_base64')
                        


                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon

                                # Guardar la imagen en un archivo con ruta dinámica

                                ruta_archivo = f"DNIVIRTUAL/dni_frontal.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(frontal_base64))


                                ruta_archivo = f"DNIVIRTUAL/dni_trasero.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(posterior_base64))






                                # Rutas de las dos imágenes que deseas agregar al PDF
                                ruta_imagen2 = f'DNIVIRTUAL/dni_frontal.jpg'
                                ruta_imagen1 = f'DNIVIRTUAL/dni_trasero.jpg'

                                # Cargar las imágenes
                                imagen1 = Image.open(ruta_imagen1)
                                imagen2 = Image.open(ruta_imagen2)

                                # Obtener dimensiones de las imágenes
                                width1, height1 = imagen1.size
                                width2, height2 = imagen2.size

                                # Determinar el espacio entre las imágenes
                                espacio_entre_imagenes = 50  # Ajusta este valor para controlar el espacio vertical entre las imágenes

                                # Determinar las dimensiones del nuevo documento PDF
                                pdf_width = max(width1, width2)
                                pdf_height = height1 + height2 + espacio_entre_imagenes

                                # Crear el archivo PDF
                                pdf = canvas.Canvas(f"DNIVIRTUAL/dni_generado{dni1}.pdf", pagesize=(pdf_width, pdf_height))

                                # Añadir la primera imagen al archivo PDF
                                pdf.drawInlineImage(ruta_imagen1, 0, height2 + espacio_entre_imagenes, width1, height1)

                                # Añadir la segunda imagen al archivo PDF debajo de la primera con el espacio entre ellas
                                pdf.drawInlineImage(ruta_imagen2, 0, 0, width2, height2)

                                # Guardar el archivo PDF
                                pdf.save()





                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)







                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                #Servicio = "RENIEC"
                                #Comando = "/dniv"
                                #status = "200"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)



                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'DNIVIRTUAL/dni_generado{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] DNI VIRTUAL </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"DNIVIRTUAL/dni_generado{dni1}.pdf"

                                if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo

                                        os.remove(ruta_imagen0)
                                    
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")

                            else:
                                
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")


                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/dniv] seguido de un número de DNI de 8 dígitos \n\n➜ EJEMPLO: [/dniv 44444444]", parse_mode="html")
        
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")



###################################################################################################################################



###################################################################################################################################








@bot.message_handler(commands=["dnie","DNIE"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/dnie 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [DNIVIRTUAL AMARILLO] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5




                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"

                        contador = len(numero)

                        if contador == 8 :



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/api/dni/electronic"
                            params = {
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                diccionario_respuesta = respuesta[0]
                                pdf_sexo = diccionario_respuesta.get('pdf_dni_electronico')
                                # Decodificar la cadena Base64
                                datos_binarios = base64.b64decode(pdf_sexo)

                                # Escribir los datos binarios en un archivo PDF
                                with open(f"PDF_ELEC/{dni1}.pdf", "wb") as archivo_pdf:
                                    archivo_pdf.write(datos_binarios)

                                print("Archivo PDF creado correctamente.")



                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon



                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'PDF_ELEC/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] DNI ELECTRONICO </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"PDF_ELEC/{dni1}.pdf"



                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se encontro el dni en planilla":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/dnie] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/dnie 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




###################################################################################################################################



@bot.message_handler(commands=["mtc","MTC"])
def cmd_dni(message):

    mtc = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not mtc:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/mtc 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [MTC] {mtc}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5
                    

                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{mtc}"

                        contador = len(numero)

                        if contador == 8 :
                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {mtc}", parse_mode="html")




                        

                            url = f"http://161.132.48.93:5000/api/mtc"

                            params = {
                                "token":"faCXvacYrJNje8I9&",
                                "dni": mtc,
                                
                            }






                        


                            response = requests.get(url, params=params)
                            status = response.status_code
                            print(response)
                    

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados'][0]

                                Nro_licencia = respuesta.get('Nro_licencia')


                                Categoria_licencia = " ".join(respuesta.get('Categoria_licencia', []))

                                categoria_dividida = Categoria_licencia.split(' ')

                                if len(categoria_dividida) == 2:
                                    categoria_principal = categoria_dividida[0]
                                    categoria_secundaria = categoria_dividida[1]
                                else:
                                    categoria_principal = Categoria_licencia
                                    categoria_secundaria = None



                                FechaExpedicion = respuesta.get('FechaExpedicion')
                                FechaRevalidacion = respuesta.get('FechaRevalidacion')

                                TIPO_dni = "DNI"





                                Servicio =  respuesta.get('Correlato')



                                Nro_documento = mtc


                                restricciones = respuesta.get('Restricciones')


                                grupo_sanginio = respuesta.get('GrupoSanguineo')

                                dona_organos = respuesta.get('DonacionOrganos')

                                #print(grupo_sanginio)




                                url = f"http://161.132.48.93:5000/api/reniec_buscar"

                                params = {
                                    "dni": mtc
                                }




                                #print("hacienod l consulta ")


                                response = requests.get(url, params=params)
                                #print(response)
                        

                                
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")
                                else:

                                    #print(data)
                    
                                    apePaterno = respuesta["apePaterno"]
                                    apeMaterno = respuesta["apeMaterno"]
                                    preNombres = respuesta["preNombres"]
                                    fecha_nacimiento = respuesta["feNacimiento"]

                                    direcion = respuesta["desDireccion"]
                        
                        

                                    foto_codificada = respuesta["foto"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{mtc}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                                    foto_codificada = respuesta["firma"]

                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{mtc}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/fotos1.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))




                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)






                                    # Abre ambas imágenes
                                    imagen_fondo = Image.open(f'MTC/Licencia.jpg')
                                    imagen_superpuesta = Image.open(f'FOTOS_RE/fotos0.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (635,822) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)


                                    posicion = (1850, 1029)
                                    imagen_fondo.paste(imagen_superpuesta, posicion)
        

                                    #firma

                                    imagen_superpuesta = Image.open(f'FOTOS_RE/fotos1.jpg')

                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (600,250) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)


                                    posicion = (1900, 1860)
                                    imagen_fondo.paste(imagen_superpuesta, posicion)



                                    dibujar = ImageDraw.Draw(imagen_fondo)


                                    #LICENCIA

                                    texto1 = f"{Nro_licencia}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 650)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #CLASE

                                    texto1 = f"{categoria_principal}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 810)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #CATEGORIA

                                    texto1 = f"{categoria_secundaria}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (855, 810)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #FECHA EXPEDICION

                                    texto1 = f"{FechaExpedicion}"
                            
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 970)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)







                                    #FECHA REVELACION

                                    texto1 = f"{FechaRevalidacion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 1130)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)





                                    #apellidos
                                    texto1 = f"{apePaterno} {apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 1500)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 55)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #NOMBRES

                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 1660)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 55)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #DNI

                                    texto1 = f"{TIPO_dni} {Nro_documento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 1830)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #servicio

                                    texto1 = f"{Servicio}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 1980)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #numero primegenico

                                    texto1 = f"{Nro_documento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (590, 1980)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #FECHA NACMIENTO 

                                    texto1 = f"{fecha_nacimiento}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 2140)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #DIRECION 

                                    texto1 = f"{direcion}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 2300)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 50)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    #RESTRINCION 

                                    texto1 = f"{restricciones}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (260, 2550)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)




                                    #GRUPO SANGINIO

                                    texto1 = f"{grupo_sanginio}"
                    
                                    ubicacion1 = (260, 2780)

                    
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #DONACION DE ORGANO

                                    texto1 = f"{dona_organos}"
                    
                                    ubicacion1 = (260, 2950)

                    
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 60)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    imagen_fondo.save(f'MTC/{mtc}.jpg')




                                    # Cargar la imagen
                                    img = Image.open(f'MTC/{mtc}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"MTC/{mtc}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'MTC/{mtc}.jpg', 0, 0)

                                    # Guardar el archivo PDF
                                    pdf.save()






                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon


                                    #Servicio = "MTC LICENCIA"
                                    #Comando = "/mtc"
                                    #dni1 = mtc
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                    #thumbnail sirve enviar el pdf con foto 

                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'MTC/{mtc}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] LICENCIA CONDUCIR </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{mtc}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)



                                    ruta_imagen1 = f"MTC/{mtc}.jpg"
                                    ruta_imagen2 = f"MTC/{mtc}.pdf"



                                    if os.path.exists(ruta_imagen1):
                                        # Eliminar el archivo

                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                                                                
                                        print(f"Archivo {ruta_imagen1} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen1} no existe.")





                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ Error en la consulta a la API", parse_mode="html")

                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/mtc] seguido de un número de DNI de 8 dígitos \n\n➜ EJEMPLO: [/mtc 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")







###################################################################################################################################


@bot.message_handler(commands=["ppt","PPT"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/ppt 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [PAPELETAS] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5




                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"

                        contador = len(numero)

                        if contador == 8 :



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/api/mtc_papeletas"
                            token = "faCXvacYrJNje8I9"
                            params = {
                                "token": token,
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['resultados_pdf']
                                #diccionario_respuesta = respuesta[0]
                                pdf_sexo = respuesta.get('pdf')
                                # Decodificar la cadena Base64
                                datos_binarios = base64.b64decode(pdf_sexo)

                                # Escribir los datos binarios en un archivo PDF
                                with open(f"PTT/{dni1}.pdf", "wb") as archivo_pdf:
                                    archivo_pdf.write(datos_binarios)

                                print("Archivo PDF creado correctamente.")



                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon



                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'PTT/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] PAPELETAS MTC </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"PTT/{dni1}.pdf"



                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Mtc</b> no está disponible en este momento o algo ocurrio en el servidor", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/ppt] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/ppt 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




###################################################################################################################################







@bot.message_handler(commands=["telp","TELP"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/telp 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TELEFONIA] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5




                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"

                        contador = len(numero)

                        if contador == 8 :



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)


                        
                    
                            url = f"http://161.132.48.93:5000/buscar/telp"

                            
                            params = {
                                "dni": dni1
                            }
                            
                            



                            response = requests.get(url, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                if respuesta:

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon


                                    mensaje =""

                                    contadores = 0
                                    valor_x = 0


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
        
                                    
                                    for lote in respuesta:
                
                                            
                                        dni = lote['dni']
                                        operador = lote['operador']
                                        plan = lote['plan'] 
                                        mayusculas = operador.upper()
                                        telefono = lote['tel1']
                                        tipo = lote['tipo']




                                        valor_x +=1






                                        print(f"- DNI : {dni} -> NUMERO : {telefono}")  
                                            
                                        mensaje +=f"<b>{valor_x}. Número de Teléfono: </b>\n\n"
                                        mensaje +=f"<b>• DOCUMENTO →</b> <code>{dni}</code>\n"
                                        mensaje +=f"<b>• TELEFONO →</b> <code>{telefono}</code>\n"                                      
                                        mensaje +=f"<b>• OPERADOR →</b> <code>{mayusculas}</code>\n"                                      
                                        mensaje +=f"<b>• PLAN →</b> <code>{plan}</code>\n"
                                        mensaje +=f"<b>• TIPO →</b> <code>{tipo}</code>\n\n"





                                        contadores += 1
                                        if contadores % 10== 0 or contadores == len(respuesta):



                                            bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº2</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                                            mensaje = ""

                                    if len(mensaje) > 0:

                                        bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº2</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se encontro el informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")


                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/telp] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/telp 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


###################################################################################################################################



@bot.message_handler(commands=["tel","TEL"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/tel 74123918</code>\n'
        texto +=f'<code>/tel 975155013</code>\n'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TELEFONIA] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 3



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"

                        contador = len(numero)

                        if contador == 8 or contador == 9:



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)


                        
                    
                            url = f"http://161.132.48.93:5000/api/telefonos"

                            token = "faCXvacYrJNje8I9"
                            params = {
                                "token": token,
                                "dni": dni1
                            }
                            
                            



                            response = requests.get(url, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                if respuesta:

                                    
                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon


                                    mensaje =""

                                    contadores = 0
                                    valor_x = 0


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
        
                                    
                                    for lote in respuesta:
                
                                            
                                        dni = lote['DOCUMENTO']
                                        try:
                                            titular = lote['TITULAR']
                                        except KeyError:
                                            titular = ""
                                    
                                
                                        
                                        año1 = lote['ACTIVACION']
                                        operador = lote['OPERADOR']
                                        plan = lote['PLAN'] 
                                        mayusculas = operador.upper()
                                        telefono = lote['NUMERO']




                                        valor_x +=1






                                        print(f"- DNI : {dni} -> NUMERO : {telefono}")  
                                            
                                        mensaje +=f"<b>{valor_x}. Número de Teléfono: </b>\n\n"
                                        mensaje +=f"<b>• DOCUMENTO →</b> <code>{dni}</code>\n"
                                        mensaje +=f"<b>• TITULAR →</b> <code>{titular}</code>\n"
                                        mensaje +=f"<b>• TELEFONO →</b> <code>{telefono}</code>\n"                                      
                                        mensaje +=f"<b>• OPERADOR →</b> <code>{mayusculas}</code>\n"                                      
                                        mensaje +=f"<b>• PLAN →</b> <code>{plan}</code>\n"
                                        mensaje +=f"<b>• FECHA →</b> <code>{año1}</code>\n\n"




                                        contadores += 1
                                        if contadores % 10== 0 or contadores == len(respuesta):

                                            

                                            bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº1</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                                            mensaje = ""

                                    if len(mensaje) > 0:

                                        bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº1</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se pudo obtener datos en la consulta":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"Error el numero no contiene 9 o 8 dijitos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/tel] seguido de un número de DNI 8 o NUMERO  o 9 dígitos\n\n➜ EJEMPLO: [/tel 44444444]\n➜ EJEMPLO: [/tel 975155013]", parse_mode="html")

                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/tel] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/tel 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


###################################################################################################################################


@bot.message_handler(commands=["telpf","TELPF"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/telpf 74123918</code>\n'
        texto +=f'<code>/telpf 975155013</code>\n'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TELEFONIA] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8 or contador == 9:
                        
                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)

                            url = f"http://161.132.48.93:5000/api/telefonos"
                            token ="faCXvacYrJNje8I9"

                            params ={
                                "token": token,
                                "dni": dni1
                            }
                            
                            



                            response = requests.get(url, params=params)
                            status = response.status_code
                            #print(response.content)

                        
                            if response.status_code == 200:
                                data = response.json()
                                print(data)
                                respuesta = data['Resultados']
                                if respuesta:
                                    primer_resultado = respuesta[0]

                                    dni_consuta_por_numero = primer_resultado['DOCUMENTO']
                                    print("ELDNI ES ",      dni_consuta_por_numero)

                                    #print("repuestas1",respuesta)

                                    
                                    # Inicializar listas y contador para guardar datos cada tres elementos
                                    datos_cada_tres = []
                                    temp_data = {}
                                    contador = 0

                                    for elemento in respuesta:
                                        # Hacer algo con los datos aquí, como los pasos que ya tienes
    
                                        # Supongamos que los valores ya están asignados
    



                                        # Guardar los valores en un diccionario con un contador
                                        temp_data[f'dni{contador }'] = elemento['DOCUMENTO']
                                        temp_data[f'plan{contador }'] = elemento['PLAN']
                                        temp_data[f'operador{contador}'] = elemento['OPERADOR'].upper()
                                        temp_data[f'telefono{contador}'] = elemento['NUMERO']
                                        temp_data[f'fecha{contador}'] = elemento['ACTIVACION']

                                        contador += 1

                                        # Cada tres elementos, guarda los datos en una lista y reinicia el diccionario temporal y el contador
                                        if contador % 3 == 0:
                                            datos_cada_tres.append(temp_data)
                                            temp_data = {}
                                            contador = 0
                                        elif contador == len(respuesta):  # Si es el último elemento y no es múltiplo de tres, agrégalo a datos_cada_tres
                                            datos_cada_tres.append(temp_data)


                                    # Convertir la lista de diccionarios a formato JSON
                                    datos_json = json.dumps(datos_cada_tres)

                                    # Imprimir o hacer algo con los datos JSON
                                    #print(datos_json)

                                    #FALT RENIECfaCXvacYrJNje8I9
                                    
                                    url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni_consuta_por_numero}"
    

                                    headers = {
                                        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                                        "accept-language": "es-419,es;q=0.9",
                                        "cache-control": "max-age=0",
                                        "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                                        "sec-ch-ua-mobile": "?0",
                                        "sec-ch-ua-platform": "\"Windows\"",
                                        "sec-fetch-dest": "document",
                                        "sec-fetch-mode": "navigate",
                                        "sec-fetch-site": "none",
                                        "sec-fetch-user": "?1",
                                        "upgrade-insecure-requests": "1"
                                    }
                                    print("HACIENDO CONSULTA EN OPSITEL")


                                    response = requests.get(url, headers=headers)
                                    #print(response)
                        
    
                                    if response.status_code == 200:
                                        data = response.json()
    
                                        respuesta = data['Respuesta'][0]

                                        if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                        elif respuesta == f"Reniec OFF":
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"⚠️ EL SERVICIO DE OPSITEL ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                        elif respuesta == f"ERROR EN LA RESPUESTA":
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                        elif respuesta == f"ERRO DEL SERVIDOR":
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 

                                        elif respuesta == "dni cancelado":
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                            bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")

                                        else:
                                        
    
                                    
                                            respuesta = data['Respuesta'][0]
                        
                                            nuDni = respuesta["nuDni"]
                                            apePaterno = respuesta["apePaterno"]
                                            apeMaterno = respuesta["apeMaterno"]
                                            preNombres = respuesta["preNombres"]



                                            foto_codificada = respuesta["foto"]



                                            # Guardar la imagen en un archivo con ruta dinámica
                                            dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                            ruta_archivo = f"FOTOS_RE/{dni1}.jpg"  # Ruta y nombre de archivo con variable dni1
                                            with open(ruta_archivo, "wb") as archivo:
                                                archivo.write(base64.b64decode(foto_codificada))




                                            # Convertir JSON a Python
                                            parsed_data = json.loads(datos_json)

                                            data = parsed_data[0]


                                            



                                            numero01 = data["telefono0"]
                                            operador01 = data["operador0"]
                                            fecha01 = data["fecha0"]
                                            fech01 = fecha01
                                            hora01 = ""
                                            plan01 = data["plan0"]

                                            #print(data)



                                            try:
                                                numero02 = data["telefono1"]
                                                operador02 = data["operador1"]
                                                fecha02 = data["fecha1"]
                                                fech02 = fecha02
                                                hora02 = ""
                                                plan02 = data["plan1"]
                                            except KeyError:
                                                numero02 = "sin informacion"
                                                operador02 = "sin informacion"
                                                fecha02 = "sin informacion"
                                                fech02 = "sin informacion"
                                                hora02 = "sin informacion"
                                                plan02 = "sin informacion"



                                            try:
                                                numero03 = data["telefono2"]
                                                operador03 = data["operador2"]
                                                fecha03 = data["fecha2"]
                                                fech03 = fecha03
                                                hora03 = ""
                                                plan03 = data["plan2"]
                                            except KeyError:
                                                numero03 = "sin informacion"
                                                operador03 = "sin informacion"
                                                fecha03 = "sin informacion"
                                                fech03 = "sin informacion"
                                                hora03 = "sin informacion"
                                                plan03 = "sin informacion"






                                            # Abre ambas imágenes
                                            imagen_fondo = Image.open(f'TELEFONOSPDF/ficha_opsitel.jpg')
                                            imagen_superpuesta = Image.open(f'FOTOS_RE/{dni1}.jpg')

                                            # Ajusta el tamaño de la imagen superpuesta
                                            nuevo_tamano = (193,210) # especifica el tamaño deseado
                                            imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                            # Pega la imagen superpuesta sobre la imagen de fondo
                                            posicion = (665, 185) # especifica la posición donde se pegará la imagen superpuesta
                                            imagen_fondo.paste(imagen_superpuesta, posicion)




                                            # Crea un objeto ImageDraw para dibujar sobre la imagen
                                            dibujar = ImageDraw.Draw(imagen_fondo)

                                            #dni
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{nuDni}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 140)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 30)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{preNombres} {apePaterno} {apeMaterno}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (150, 190)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                            #comienza los numeros 


                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{numero01}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 390)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)

                                            #OPERADORA1
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{operador01}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 430)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                            #PLAN1
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{plan01}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 470)#160

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                            #FECHA DE ACTIVACION1
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{fech01}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 508)#220

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                            #HORA DE ACTIVACION1
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{hora01}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 543)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)






                                            #PARTE2


                                            #NUMERO2
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{numero02}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 639)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                            #OPERADORA2
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{operador02}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 679)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)


                                            #PLAN2
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{plan02}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 719)#160

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)







                                            #FECHA DE ACTIVACION2
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{fech02}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 755)#220

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                            #HORA DE ACTIVACION2
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{hora02}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 790)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)







                                            #PARTE 3


                                            #NUMERO3
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{numero03}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 887)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)





                                            #OPERADORA3
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{operador03}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 925)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                            #PLAN3
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{plan03}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 965)#160

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                            #FECHA DE ACTIVACION3
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{fech03}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 1001)#220

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)



                                            #HORA DE ACTIVACION3
                                            # Define la ubicación y el texto a agregar
                                            texto1 = f"{hora03}"
                                            #y=costado ,x arriba pa abajo
                                            ubicacion1 = (240, 1037)

                                            # Define la fuente del texto
                                            fuente1 = ImageFont.truetype("letras/arial.ttf", 20)

                                            # Agrega el texto a la imagen
                                            dibujar.text(ubicacion1, texto1, fill=(255, 255, 255), font=fuente1)




                                            # Guarda la imagen con el texto agregado
                                            imagen_fondo.save(f'TELEFONOSPDF/{dni1}.jpg')

                                    
                                            "segundo"
                                            # Cargamos la imagen

                    

                                            # Cargar la imagen
                                            img = Image.open(f'TELEFONOSPDF/{dni1}.jpg')

                                            # Crear el archivo PDF
                                            pdf = canvas.Canvas(f"TELEFONOSPDF/{dni1}.pdf", pagesize=img.size)

                                            # Añadir la imagen al archivo PDF
                                            pdf.drawImage(f'TELEFONOSPDF/{dni1}.jpg', 0, 0)
        
                                            # Guardar el archivo PDF
                                            pdf.save()





                                            # Leer el JSON desde el archivo (CREDITOS)



                                            recipient_id = message.from_user.id
                                            consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                            if 5000 <= drgon <= 50000:
                                                valor_cred = "♾"

                                            else:
                                                valor_cred = drgon



                                            #Servicio = "FICHA TELEFONICA"
                                            #Comando = "/opsitel"
                                            #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
 



                                            hfirst_name=message.from_user.first_name
                                            huserid=message.from_user.id
                                            usernombre= f"{hfirst_name}"
                                            bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                            #thumbnail sirve enviar el pdf con foto 

                                            thumbnail_path = f'TELEFONOSPDF/{dni1}.jpg'
                                            thumbnail = open(thumbnail_path, 'rb')
                                            document = open(f'TELEFONOSPDF/{dni1}.pdf', 'rb')
                                            bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] FICHA TELEFONICA </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)


                                            ruta_imagen0 = f"FOTOS_RE/{dni1}.jpg"
                                            ruta_imagen1 = f"TELEFONOSPDF/{dni1}.jpg"
                                            ruta_imagen2 = f"TELEFONOSPDF/{dni1}.pdf"

        
                                            if os.path.exists(ruta_imagen0):
                                                # Eliminar el archivo
                                                os.remove(ruta_imagen0)
                                                os.remove(ruta_imagen1)
                                                os.remove(ruta_imagen2)                                                                                
                                                print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                            else:
                                                print(f"El archivo {ruta_imagen0} no existe.")
                                    



                            else:
                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se pudo obtener datos en la consulta":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"Error el numero no contiene 9 o 8 dijitos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/telpf] seguido de un número de DNI 8 o NUMERO  o 9 dígitos\n\n➜ EJEMPLO: [/telpf 44444444]\n➜ EJEMPLO: [/telpf 975155013]", parse_mode="html")

                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")
                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/telpf] seguido de un número de DNI 8 o NUMERO  o 9 dígitos\n\n➜ EJEMPLO: [/telpf 44444444]\n➜ EJEMPLO: [/telpf 975155013]", parse_mode="html")

                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")



###################################################################################################################################






@bot.message_handler(commands=["celx","CELX"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/celx 74123918</code>\n'
        texto +=f'<code>/celx 975135013</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TELEFONIA celx] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5




                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"

                        contador = len(numero)

                        if contador == 8 or contador == 9 :



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)


                        
                    
                            url = f"http://161.132.47.57:5000/api/test_tel"

                            
                            params = {
                                "dni": dni1
                            }
                            
                            



                            response = requests.get(url, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Respuesta']
                                if respuesta:

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon


                                    mensaje =""

                                    contadores = 0
                                    valor_x = 0


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
        
                                    
                                    for lote in respuesta:
                
                                            
                                        dni = lote['documento']
                                        Nombres =  lote.get('Nombres', '')
                                        operador = lote['origen']
                                        plan = lote['plan'] 
                                        telefono = lote['Numero']
                                        tipo = lote['tipo']
                                        fecha = lote['fecha']



                                        valor_x +=1






                                        print(f"- DNI : {dni} -> NUMERO : {telefono}")  
                                            
                                        mensaje +=f"<b>{valor_x}. Número de Teléfono: </b>\n\n"
                                        mensaje +=f"<b>• DOCUMENTO →</b> <code>{dni}</code>\n"
                                        mensaje +=f"<b>• TITULAR →</b> <code>{Nombres}</code>\n"
                                        mensaje +=f"<b>• TELEFONO →</b> <code>{telefono}</code>\n"                                      
                                        mensaje +=f"<b>• OPERADOR →</b> <code>{operador}</code>\n"                                      
                                        mensaje +=f"<b>• PLAN →</b> <code>{plan}</code>\n"
                                        mensaje +=f"<b>• TIPO →</b> <code>{tipo}</code>\n"
                                        mensaje +=f"<b>• FECHA →</b> <code>{fecha}</code>\n\n"





                                        contadores += 1
                                        if contadores % 10== 0 or contadores == len(respuesta):



                                            bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº3</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                                            mensaje = ""

                                    if len(mensaje) > 0:

                                        bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - TELEFONIA Nº3</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")


                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se encontro el informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")


                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/telp] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/telp 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")














###################################################################################################################################



















comandos_ag = {}
@bot.message_handler(commands=["ag","AG"])
def cmd_dni(message):












    dni1 = "".join(message.text.split()[1:2])



    user_id = message.from_user.id
    print(user_id)
    comandos_ag[user_id] = "/ag"


    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/ag 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:


        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TELEFONIA] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:


                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                        

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/api/arbol_v1"
                            token = "faCXvacYrJNje8I9"
                            params = {
                                "token": token,
                                "dni" : dni1
                            }


                            print("hacienod l consulta ")


                            try:
                                response = requests.get(url, params=params,timeout=20)
                                print(response)
                                status = response.status_code
                        

                                if response.status_code == 200:
                                    data = response.json()
                                    datos = data.get("Resultados", [])
                                    # Divide los diccionarios en lotes de 10
                                    lotes_de_diccionarios = [datos[i:i + 10] for i in range(0, len(datos), 10)]

                                    # Imprime el número de páginas
                                    numero_de_paginas = len(lotes_de_diccionarios)
                                    print(f"El número total de páginas es: {numero_de_paginas}")
                                    print("La respuesta en formato JSON es:")

                                    # Leer el JSON desde el archivo (CREDITOS)

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)



                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "RENIEC ARBOL"
                                    #Comando = "/ag"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                    if datos:

                                        #print(data)

                                        mensaje= ""
                                        contadores = 0
                                        contador_paginas = 0
                                


                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        dnis = []

                                        contadores = 0
                                        keyboard = InlineKeyboardMarkup(row_width=2)
                                        buttons = []
                                        for persona in datos:
                                            dni = persona.get('nuDni')
                                            dnis.append(dni)
                                            digitoVerificacion = persona.get('digitoVerificacion')
                                            Apellidos = persona.get('Apellidos')



                                            nombres = persona.get('preNombres')
                                            genero = persona.get('sexo')
                                            edad = persona.get('nuEdad')
                                            tipo = persona.get('tipo')
                                            verificacion = persona.get('verificacion')

                            
                                    
                                            print(f"- DNI : {dni} -> NUMERO : {tipo}")  
                                            

                                            mensaje +=f"<b>•DOCUMENTO →</b> <code>{dni} -{digitoVerificacion}</code>\n"
                                            mensaje +=f"<b>•APELLIDOS →</b> <code>{Apellidos}</code>\n"
                                            mensaje +=f"<b>•NOMBRES →</b> <code>{nombres}</code>\n"                                  
                                            mensaje +=f"<b>•GENERO →</b> <code>{genero}</code>\n"
                                            mensaje +=f"<b>•EDAD →</b> <code>{edad}</code>\n"
                                            mensaje +=f"<b>•TIPO →</b> <code>{tipo}</code>\n"
                                            mensaje +=f"<b>•VERIFICACION RELACION→</b> <code>{verificacion}</code>\n\n"



                                            contadores += 1


                                            button = InlineKeyboardButton(dni, callback_data=f"arbol_dni_{dni}")
                                            buttons.append(button)


                                            if contadores % 10== 0 or contadores == len(datos):

                                                contador_paginas += 1
                                                ## Dividir los botones en filas de dos
                                                for i in range(0, len(buttons), 3):
                                                    keyboard.row(*buttons[i:i + 3])
                                            

                                                bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → ARBOL GENEALOGICO</b>\n\n[{contador_paginas}/{numero_de_paginas}]\n\n{mensaje} ↞ Puedes visualizar la foto de una coincidencia gratuitamente antes de usar /dni \n\n💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html", reply_markup=keyboard)

                                                mensaje = ""
                                                # Reiniciar teclado para los próximos 10 botones
                                                keyboard = InlineKeyboardMarkup(row_width=2)
                                                buttons = []


                                        if len(mensaje) > 0:
                                            contador_paginas += 1

                                            bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] → ARBOL GENEALOGICO</b>\n\n[{contador_paginas}/{numero_de_paginas}]\n\n{mensaje} ↞ Puedes visualizar la foto de una coincidencia gratuitamente antes de usar /dni \n\n💰 Credits : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html", reply_markup=keyboard)
                                    else:
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"[⚠️] No se encontro Informacion", parse_mode="html")

                                else:
                                    error = response.json()
                                    
                                    respuesta  = error.get("error")

                                    if  respuesta == f"No hay informacion":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"[⚠️] No hay informacion", parse_mode="html")

                                    elif respuesta == f"Error en la consulta a la API":
                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        bot.reply_to(message,f"[⚠️] EL SERVICIO DE ARBOL ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                    else:



                                        bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                        # Mensaje de error
                                        error_message = f"[📢] ¡Ups! El servicio de ARBOL no está disponible"

                                        # Enviar mensaje de error al chat de Telegram
                                        bot.send_message(message.chat.id, error_message, parse_mode="html")





                            except requests.Timeout:
                                print("La solicitud ha superado el tiempo de espera.")
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                bot.reply_to(message,f"[⚠️] No se encontro informacion", parse_mode="html")
                                


# Manejar las interacciones con los botones _ARBOL
@bot.callback_query_handler(func=lambda call: call.data.startswith("arbol_dni_"))
def handle_callback_query(call):
    # Obtener el ID del usuario que realizó la consulta
    user_id = call.from_user.id


    message_id = call.message.message_id
    # Verificar si el usuario ha ejecutado el comando "/hogar" antes de permitir la interacción con los botones
    if user_id in comandos_ag and comandos_ag[user_id] == "/ag":
        # El usuario ejecutó el comando "/hogar", permitir la interacción con los botones
        dni = call.data.split("_")[2]
        #bot.reply_to(call.message, f"Este es el DNI seleccionado: {dni}")






        url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni}"


        headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "es-419,es;q=0.9",
            "cache-control": "max-age=0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1"
        }
        print("hacienod l consulta ")


        response = requests.get(url, headers=headers)
        print(response)
        

        if response.status_code == 200:
            data = response.json()
    
            respuesta = data['Respuesta'][0]

            if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
            
                bot.reply_to(call.message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

            elif respuesta == f"Reniec OFF":
            
                bot.reply_to(call.message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

            elif respuesta == f"ERROR EN LA RESPUESTA":
            
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

            elif respuesta == f"ERRO DEL SERVIDOR":
            
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


            elif respuesta == "dni cancelado":
            
                bot.reply_to(call.message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")

            else:
                respuesta = data['Respuesta'][0]



                foto_codificada = respuesta["foto"]



                # Guardar la imagen en un archivo con ruta dinámica
                dni2 = f"{dni}"  # Valor de ejemplo para dni1
                ruta_archivo = f"/root/BLAK_DATA_X/FOTOS_RE/foto1.jpg"  # Ruta y nombre de archivo con variable dni1
                with open(ruta_archivo, "wb") as archivo:
                    archivo.write(base64.b64decode(foto_codificada))







                nuDni = dni



                foto = open(f'/root/BLAK_DATA_X/FOTOS_RE/foto1.jpg', 'rb')


                #QUITA CREDITOS
                bot.send_chat_action(call.message.chat.id, "upload_photo")

                bot.send_photo(call.message.chat.id, foto,f"<b>DNI:</b> <code>{nuDni}</code>\n\n",parse_mode="html", reply_to_message_id=message_id)
                
                ruta_imagen0 = f"/root/BLAK_DATA_X/FOTOS_RE/foto1.jpg"

                if os.path.exists(ruta_imagen0):
                    # Eliminar el archivo

                    os.remove(ruta_imagen0)
                
                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")

                else:
                    print(f"El archivo {ruta_imagen0} no existe.")





    else:
        print(f"alvertencia {user_id}")
        # El usuario no ha ejecutado el comando "/hogar", informar que no tiene permiso para interactuar con los botones
        bot.answer_callback_query(call.id, text='No puedes usar esta opcion porque tu no ejecutastes este comando.', show_alert=True)


###################################################################################################################################




@bot.message_handler(commands=["actn","ACTN"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/actn 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [ACTAS NACMIENTO] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 8 :


                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/api/acta_nacmiento"
                            params = {
                                "token": "faCXvacYrJNje8I9",
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            

                            if response.status_code == 200:
                                data = response.json()
                                resultados = data.get('Resultados',[])

                                print("")

                                primer_resultado = resultados[0]



                                Tipo_Acta = primer_resultado.get('Tipo_Acta','')                          
                                Fecha_Registro = primer_resultado.get('Fecha_Registro','')
                                N_Acta = primer_resultado.get('N_Acta','')
                                apePaterno = primer_resultado.get('apePaterno','')
                                apeMaterno = primer_resultado.get('apeMaterno','')
                                nuDni = primer_resultado.get('nuDni','')
                                preNombres = primer_resultado.get('preNombres','')
                                imagenActaAnverso = primer_resultado.get('imagenActaAnverso')
                                imagenActaReverso = primer_resultado.get('imagenActaReverso')




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTAN/imagen1.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaAnverso))




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTAN/imagen2.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaReverso))








                                imagen1 = "ACTAN/imagen1.jpg"
                                imagen2 = "ACTAN/imagen2.jpg"

                                # Cargar las imágenes
                                img1 = Image.open(imagen1)
                                img2 = Image.open(imagen2)

                                # Crear el archivo PDF
                                pdf = canvas.Canvas(f"ACTAN/{dni1}.pdf", pagesize=img1.size)

                                # Añadir la primera imagen a la primera página del archivo PDF
                                pdf.drawImage(imagen1, 0, 0)

                                # Añadir una nueva página para la segunda imagen
                                pdf.showPage()

                                # Añadir la segunda imagen a la segunda página del archivo PDF
                                pdf.drawImage(imagen2, 0, 0)

                                # Guardar el archivo PDF
                                pdf.save()





















                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)

                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon

                                #Servicio = "actas reniec"
                                #Comando = "/actn"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)


                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'ACTAN/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] ACTA NACMIENTO </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"ACTAN/{dni1}.pdf"
                                ruta_imagen1 = f"ACTAN/imagen1.jpg"
                                ruta_imagen2 = f"ACTAN/imagen2.jpg"


                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                    os.remove(ruta_imagen1)
                                    os.remove(ruta_imagen2)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")


                                elif respuesta == f"DNI tiene mas de 18 años":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] El DNI tiene mas de 18 años", parse_mode="html")





                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/actn] seguido de un número de DNI de 8 dígitos \n\n➜ EJEMPLO: [/actn 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


###################################################################################################################################


@bot.message_handler(commands=["actmatri","ACTMATRI"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/actmatri 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [ACTAS MATRIMONIO] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 8 :


                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/api/acta_matrimonio"
                            params = {
                                "token": "faCXvacYrJNje8I9",
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                resultados = data.get('Resultados',[])

                                primer_resultado = resultados[0]



                                Tipo_Acta = primer_resultado.get('Tipo_Acta','')                          
                                Fecha_Registro = primer_resultado.get('Fecha_Registro','')
                                N_Acta = primer_resultado.get('N_Acta','')
                                apePaterno = primer_resultado.get('apePaterno','')
                                apeMaterno = primer_resultado.get('apeMaterno','')
                                nuDni = primer_resultado.get('nuDni','')
                                preNombres = primer_resultado.get('preNombres','')
                                imagenActaAnverso = primer_resultado.get('imagenActaAnverso')
                                imagenActaReverso = primer_resultado.get('imagenActaReverso')




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTAMATRI/imagen1.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaAnverso))




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTAMATRI/imagen2.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaReverso))








                                imagen1 = "ACTAMATRI/imagen1.jpg"
                                imagen2 = "ACTAMATRI/imagen2.jpg"

                                # Cargar las imágenes
                                img1 = Image.open(imagen1)
                                img2 = Image.open(imagen2)

                                # Crear el archivo PDF
                                pdf = canvas.Canvas(f"ACTAMATRI/{dni1}.pdf", pagesize=img1.size)

                                # Añadir la primera imagen a la primera página del archivo PDF
                                pdf.drawImage(imagen1, 0, 0)

                                # Añadir una nueva página para la segunda imagen
                                pdf.showPage()

                                # Añadir la segunda imagen a la segunda página del archivo PDF
                                pdf.drawImage(imagen2, 0, 0)

                                # Guardar el archivo PDF
                                pdf.save()








                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)

                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon


                                #Servicio = "ACTA MATRIMONIO"
                                #Comando = "/actam"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)



                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'ACTAMATRI/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] ACTA MATRIMONIO </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"ACTAMATRI/{dni1}.pdf"
                                ruta_imagen1 = f"ACTAMATRI/imagen1.jpg"
                                ruta_imagen2 = f"ACTAMATRI/imagen2.jpg"


                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                    os.remove(ruta_imagen1)
                                    os.remove(ruta_imagen2)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")


                                elif respuesta == f"DNI tiene mas de 18 años":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] El DNI tiene mas de 18 años", parse_mode="html")





                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/actmatri] seguido de un número de DNI de 8 dígitos \n\n➜ EJEMPLO: [/actmatri 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


###################################################################################################################################





@bot.message_handler(commands=["actdef","ACTDEF"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/actdef 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [ACTAS DEFUNCION] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 8 :





                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/api/acta_defuncion"
                            params = {
                                "token": "faCXvacYrJNje8I9",
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                resultados = data.get('Resultados',[])

                                primer_resultado = resultados[0]



                                Tipo_Acta = primer_resultado.get('Tipo_Acta','')                          
                                Fecha_Registro = primer_resultado.get('Fecha_Registro','')
                                N_Acta = primer_resultado.get('N_Acta','')
                                apePaterno = primer_resultado.get('apePaterno','')
                                apeMaterno = primer_resultado.get('apeMaterno','')
                                nuDni = primer_resultado.get('nuDni','')
                                preNombres = primer_resultado.get('preNombres','')
                                imagenActaAnverso = primer_resultado.get('imagenActaAnverso')
                                imagenActaReverso = primer_resultado.get('imagenActaReverso')




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTADEF/imagen1.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaAnverso))




                                # Guardar la imagen en un archivo con ruta dinámica
                                dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                ruta_archivo = f"ACTADEF/imagen2.jpg"  # Ruta y nombre de archivo con variable dni1
                                with open(ruta_archivo, "wb") as archivo:
                                    archivo.write(base64.b64decode(imagenActaReverso))








                                imagen1 = "ACTADEF/imagen1.jpg"
                                imagen2 = "ACTADEF/imagen2.jpg"

                                # Cargar las imágenes
                                img1 = Image.open(imagen1)
                                img2 = Image.open(imagen2)

                                # Crear el archivo PDF
                                pdf = canvas.Canvas(f"ACTADEF/{dni1}.pdf", pagesize=img1.size)

                                # Añadir la primera imagen a la primera página del archivo PDF
                                pdf.drawImage(imagen1, 0, 0)

                                # Añadir una nueva página para la segunda imagen
                                pdf.showPage()

                                # Añadir la segunda imagen a la segunda página del archivo PDF
                                pdf.drawImage(imagen2, 0, 0)

                                # Guardar el archivo PDF
                                pdf.save()





















                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)


                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon
                                #Servicio = "RENIEC"
                                #Comando = "/actadef"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'ACTADEF/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] ACTA DEFUNCION </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"ACTADEF/{dni1}.pdf"
                                ruta_imagen1 = f"ACTADEF/imagen1.jpg"
                                ruta_imagen2 = f"ACTADEF/imagen2.jpg"


                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                    os.remove(ruta_imagen1)
                                    os.remove(ruta_imagen2)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")


                                elif respuesta == f"DNI tiene mas de 18 años":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] El DNI tiene mas de 18 años", parse_mode="html")





                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/actdef] seguido de un número de DNI de 8 dígitos \n\n➜ EJEMPLO: [/actdef 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




###################################################################################################################################





@bot.message_handler(commands=["notas","NOTAS"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/notas 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [ACTA NOTAS] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 8 :


                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/buscar/minedu"
                            token = "faCXvacYrJNje8I9"
                            params = {
                                "token": token,
                                "dni": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                diccionario_respuesta = respuesta[0]







                                codigoModular = diccionario_respuesta.get('codigoModular')
                                descripcionGrado = diccionario_respuesta.get('descripcionGrado')
                                documento = diccionario_respuesta.get('documento')
                                idAnio = diccionario_respuesta.get('idAnio')
                                nivelColegio = diccionario_respuesta.get('nivelColegio')
                                nombreIE = diccionario_respuesta.get('nombreIE')

                                pdf_sexo = diccionario_respuesta.get('pdf64')







                                # Decodificar la cadena Base64
                                datos_binarios = base64.b64decode(pdf_sexo)

                                # Escribir los datos binarios en un archivo PDF
                                with open(f"NOTAS/{dni1}.pdf", "wb") as archivo_pdf:
                                    archivo_pdf.write(datos_binarios)

                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)

                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon



                                #Servicio = "MINEDU"
                                #Comando = "/notas"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)



                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'NOTAS/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] CONTANCIA APRENDIZAJE </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>CODIGO</b> ➟ <code> {codigoModular}</code>\n"
                                                                                                    f"<b>COLEGIO</b> ➟ <code>{nombreIE}</code>\n"
                                                                                                    f"<b>AÑO</b> ➟ <code> {idAnio}</code>\n"
                                                                                                    f"<b>NIVEL</b> ➟ <code> {nivelColegio}</code>\n"
                                                                                                    f"<b>GRADO</b> ➟ <code> {descripcionGrado}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"NOTAS/{dni1}.pdf"




                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"Los datos ingresados NO corresponden a una persona de 16 años a más, deberá solicitar la constancia mediante la opción “Apoderado”.":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información, deberá solicitar la constancia mediante la opción “Apoderado”.", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/notas] seguido de un número de DNI de 8 dígitos o numero 9 dígitos\n\n➜ EJEMPLO: [/notas 44444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")



###################################################################################################################################






@bot.message_handler(commands=["mpfn","MPFN"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/mpfn 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [MPFN] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 8 :



                        
                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                                


                            
                            url = f"http://161.132.48.93:5000/mpfn?token=faCXvacYrJNje8I9&dni={dni1}"



                            print("hacienod l consulta ")


                            response = requests.get(url)
                            print(response)



                            if response.status_code == 200:

                                print("")

                                data = response.json()


                            
    
                                respuesta = data.get('mpfn_pdf', [])

                                if respuesta:

                                    respuestav1 = respuesta[0]
                                    datos_binarios = base64.b64decode(respuestav1)
                                


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)

                                    # Leer el JSON desde el archivo (CREDITOS)


                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon
















                                    with open(f"FISCALIA/{dni1}.pdf", "wb") as archivo_pdf:
                                        archivo_pdf.write(datos_binarios)





                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'FISCALIA/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] FISCALIA PDF </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
    
                                    ruta_imagen0 = f"FISCALIA/{dni1}.pdf"

    
                                    if os.path.exists(ruta_imagen0):
                                            # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                                                                    
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")







                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información [LLEGO A SU LIMITE CONSULTAS]", parse_mode="html")




                                    

                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                # Mensaje de error
                                error_message = f"[📢] ¡Ups! El servicio de FISCALIA no está disponible en este momento O  esta en manteminiento"

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                                bot.reply_to(message,f"[❗️]DnI INVALIDO", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")
                

        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")









@bot.message_handler(commands=["placab","PLACAB"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/placab 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [BOLETA INFORMATIVA] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 6:



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/tive_placa"
                            params = {
                                "token": "faCXvacYrJNje8I9",
                                "placa": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                diccionario_respuesta = respuesta[0]
                                pdf_sexo = diccionario_respuesta.get('PDF')
                                # Decodificar la cadena Base64
                                datos_binarios = base64.b64decode(pdf_sexo)

                                # Escribir los datos binarios en un archivo PDF
                                with open(f"TIVE_PDF/{dni1}.pdf", "wb") as archivo_pdf:
                                    archivo_pdf.write(datos_binarios)

                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)

                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon

                                #Servicio = "bolte infromativa"
                                #Comando = "/placab"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'TIVE_PDF/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] BOLETA INFORMATIVA </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"TIVE_PDF/{dni1}.pdf"




                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se encontro el dni en planilla":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/placab] seguido de un número de un nmerode tu placa evite - para que la busqueda filtre\n\n➜ EJEMPLO: [/placab ARU579]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




@bot.message_handler(commands=["placav","PLACAV"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/placav 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [TARJETA VEICULAR] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)

                        if contador == 6:



                            message0 = bot.reply_to(message , f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            curl = "http://161.132.48.93:5000/tive_placa_v1"
                            params = {
                                "token":"faCXvacYrJNje8I9",
                                "placa": dni1,
                            }
                            response = requests.get(curl, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                respuesta = data['Resultados']
                                diccionario_respuesta = respuesta[0]
                                documento = diccionario_respuesta.get('documento')
                                propietario = diccionario_respuesta.get('propietario')
                                pdf_sexo = diccionario_respuesta.get('PDF')
                                # Decodificar la cadena Base64
                                datos_binarios = base64.b64decode(pdf_sexo)

                                # Escribir los datos binarios en un archivo PDF
                                with open(f"TARJETA_V/{dni1}.pdf", "wb") as archivo_pdf:
                                    archivo_pdf.write(datos_binarios)

                                print("Archivo PDF creado correctamente.")


                                # Leer el JSON desde el archivo (CREDITOS)

                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                hfirst_name=message.from_user.first_name
                                huserid=message.from_user.id
                                usernombre= f"{hfirst_name}"
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon

                                #Servicio = "TARJETA"
                                #Comando = "/placaV"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                #thumbnail sirve enviar el pdf con foto 

                                thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                thumbnail = open(thumbnail_path, 'rb')
                                document = open(f'TARJETA_V/{dni1}.pdf', 'rb')
                                bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏] TARJETA VEICULAR </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{documento}</code>\n"
                                                                                                    f"<b>PROPIETARIO</b> ➟ <code>{propietario}</code>\n"
                                                                                                    f"<b>GENERADO</b> ➟ <code> EXITOSAMENTE</code>\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)
                                


                                ruta_imagen0 = f"TARJETA_V/{dni1}.pdf"




                                if os.path.exists(ruta_imagen0):
                                    # Eliminar el archivo
                                    os.remove(ruta_imagen0)
                                                                                
                                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                else:
                                    print(f"El archivo {ruta_imagen0} no existe.")



                            else:


                                data = response.json()
                                respuesta = data['error']

                                if  respuesta == f"No se encontro el dni en planilla":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]No se encontró la información", parse_mode="html")

                                elif respuesta == f"El servicio de reniec esta en mantenimiento":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] El servicio de reniec esta en mantenimiento", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado o datos incompletos":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"Ocurrió un error inesperado el servidor no responde":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")

                                elif respuesta == f"Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] Error en la consulta a la API", parse_mode="html")

                                elif respuesta == f"DNI Cancelado en RENIEC":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ ⚠️ ] DNI Cancelado en RENIEC", parse_mode="html")
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Reniec</b> no está disponible en este momento", parse_mode="html")




                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/placav] seguido de un número de un nmerode tu placa evite - para que la busqueda filtre\n\n➜ EJEMPLO: [/placav ARU579]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")




comandos_ejecutados1 = {}
@bot.message_handler(commands=["hogar"])
def cmd_dni(message):













    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    comandos_ejecutados1[user_id] = "/hogar"
        

    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/hogar 74123918</code>'

        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [HOGAR] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:



                        numero = f"{dni1}"

                        contador = len(numero)
                        
                    

                        if contador == 8:
                        
                            message0 = bot.send_message(message.chat.id,f"⏳Consultando ... {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"


                            url = f"http://161.132.48.93:5000/buscarhogar"

                            token = "faCXvacYrJNje8I9"
                            params = {
                                "token": token,
                                "dni" : dni1
                            }





                            response = requests.get(url, params=params)
                            print("estatus ", response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
                                #print(data)
                                
                                
    
                                respuesta = data['Respuesta'][0]
                                

                                if  respuesta == f"No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro información [HG]", parse_mode="html")

                                else:


                                    respuesta = data['Respuesta'][0]
                                    #print(respuesta)

                                    dnis = []
                                    

                                    dni_base =""
                                    guardar = ""
                                    contador = 0
                                    for elemento in respuesta:
                                        dni = elemento['dni']
                                        dnis.append(dni)
                                        aPaterno = elemento['apPat']
                                        aMaterno = elemento['apMat']
                                        nombres = elemento ['Nombres']
                                        sexo = elemento ['Sexo']
                                        edad = elemento ['Edad']
                                        Fecha_Nac = elemento ['Fecha_Nac']
                                        contador += 1


                                        # Construimos una cadena con los datos del familiar actual.
                                        familiar_str = f"🏠 <b>FAMILIAR {contador}</b>\n"
                                        familiar_str += f"- <b>Nombre:</b> {nombres} {aPaterno} {aMaterno}\n"
                                        familiar_str += f"- <b>DNI:</b> {dni}\n"
                                        familiar_str += f"- <b>Edad:</b> {edad} años\n"
                                        familiar_str += f"- <b>Sexo:</b> {sexo}\n"
                                        familiar_str += f"- <b>Fecha_Nacimiento:</b> {Fecha_Nac}\n\n"

                                        # Agregamos la cadena del familiar actual a la variable 'guardar'.
                                        guardar += familiar_str

                                        dni_base += dni



                                    keyboard = InlineKeyboardMarkup(row_width=2)
                                    buttons = []
                                    for dni in dnis:
                                        button = InlineKeyboardButton(dni, callback_data=f"ver_dni_{dni}")
                                        buttons.append(button)


                                    # Dividir los botones en filas de dos
                                    for i in range(0, len(buttons), 2):
                                        keyboard.row(*buttons[i:i + 2])


                                    usernombre = message.from_user.first_name
                                    user_id = message.from_user.id
                                    hfirst_name=message.from_user.first_name
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)





                                    # Leer el JSON desde el archivo (CREDITOS)

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)




                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    #Servicio = "hogar"
                                    #Comando = "/HOGAR"

                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
                                    contador = guardar.count("FAMILIAR")




                                    bot.reply_to(message,f"<b>#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏 → META | HOGAR </b>\n\n<code>Se encontro {contador} resultados.</code>\n\n{guardar}💰 Credits : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html",reply_markup=keyboard)
                                    


                                        

                                



                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                # Mensaje de error
                                error_message = f"📢 ¡Ups! ubo un problema interno porfavor utilize otro comando /cmds.⚠️ "
                                bot.send_message(message.chat.id, error_message, parse_mode="html")
                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/hogar] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/hogar 44444444]", parse_mode="html")

                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")
                


        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")

# Manejar las interacciones con los botones /hogar
@bot.callback_query_handler(func=lambda call: call.data.startswith("ver_dni_"))
def handle_callback_query(call):
    # Obtener el ID del usuario que realizó la consulta
    user_id = call.from_user.id

    chat_id = call.from_user.id
    message_id = call.message.message_id
    # Verificar si el usuario ha ejecutado el comando "/hogar" antes de permitir la interacción con los botones
    if user_id in comandos_ejecutados1 and comandos_ejecutados1[user_id] == "/hogar":
        # El usuario ejecutó el comando "/hogar", permitir la interacción con los botones
        dni = call.data.split("_")[2]
        #bot.reply_to(call.message, f"Este es el DNI seleccionado: {dni}")




        url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni}"


        headers = {
            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
            "accept-language": "es-419,es;q=0.9",
            "cache-control": "max-age=0",
            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": "\"Windows\"",
            "sec-fetch-dest": "document",
            "sec-fetch-mode": "navigate",
            "sec-fetch-site": "none",
            "sec-fetch-user": "?1",
            "upgrade-insecure-requests": "1"
        }
        print("hacienod l consulta ")


        response = requests.get(url, headers=headers)
        print(response)
                        

        if response.status_code == 200:
            data = response.json()
    
            respuesta = data['Respuesta'][0]

            if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                
                bot.reply_to(call.message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

            elif respuesta == f"Reniec OFF":
                                    
                bot.reply_to(call.message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

            elif respuesta == f"ERROR EN LA RESPUESTA":
                
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

            elif respuesta == f"ERRO DEL SERVIDOR":
                
                bot.reply_to(call.message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html") 


            elif respuesta == "dni cancelado":
                
                bot.reply_to(call.message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")

            else:
                respuesta = data['Respuesta'][0]



                foto_codificada = respuesta["foto"]



                # Guardar la imagen en un archivo con ruta dinámica
                dni2 = f"{dni}"  # Valor de ejemplo para dni1
                ruta_archivo = f"FOTOS_RE/foto1.jpg"  # Ruta y nombre de archivo con variable dni1
                with open(ruta_archivo, "wb") as archivo:
                    archivo.write(base64.b64decode(foto_codificada))







                nuDni = dni



                foto = open(f'FOTOS_RE/foto1.jpg', 'rb')


                #QUITA CREDITOS
                bot.send_chat_action(call.message.chat.id, "upload_photo")

                bot.send_photo(call.message.chat.id, foto,f"<b>DNI:</b> <code>{nuDni}</code>\n\n",parse_mode="html", reply_to_message_id=message_id)
                
                ruta_imagen0 = f"FOTOS_RE/foto1.jpg"

                if os.path.exists(ruta_imagen0):
                    # Eliminar el archivo

                    os.remove(ruta_imagen0)
                
                    print(f"Archivo {ruta_imagen0} eliminado con éxito.")

                else:
                    print(f"El archivo {ruta_imagen0} no existe.")



    else:
        print(f"alvertencia {user_id}")
        # El usuario no ha ejecutado el comando "/hogar", informar que no tiene permiso para interactuar con los botones
        bot.answer_callback_query(call.id, text=f'No puedes usar esta opcion porque tu no ejecutastes este comando.', show_alert=True)









@bot.message_handler(commands=["pre","PRE"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/pre 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [PROPIEDADES] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)





                        if contador == 8:
                            message0 = bot.send_message(message.chat.id,f"⏳Consultando ... {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)


                        

                            url = f"http://161.132.48.93:5000/buscar/sunarp/{dni1}"




                            response = requests.get(url)
                            status  = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                validador = data["Resultados"]
                                if validador:

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon

                                    
                                    #Servicio = "propiedades"
                                    #Comando = "/pre"

                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)

                                    guardar = ""
                                    contador = 0
                                    for elemento in data["Resultados"]:
                                        documento = elemento.get('Documento')
                                        libros = elemento.get('Libros')
                                        Nombres = elemento.get('Nombres')
                                        apPaterno = elemento.get('apPaterno')
                                        apMaterno = elemento.get('apMaterno')
                                        Numero = elemento.get('Numero')
                                        Registro = elemento.get('Registro')
                                        direccion = elemento.get('direccion')
                                        estado = elemento.get('estado')
                                        numeroPartida = elemento.get('numeroPartida')
                                        numeroPlaca = elemento.get('numeroPlaca')
                                        zona = elemento.get('zona')
                                        contador += 1
                                        guardar += f"📍𝗗𝗢𝗖𝗨𝗠𝗘𝗡𝗧𝗢 ➟ <code>{documento}</code>\n𝗔𝗣𝗘𝗟𝗟𝗜𝗗𝗢𝗦 ➟ <code>{apPaterno} {apMaterno}</code>\n𝗡𝗢𝗠𝗕𝗥𝗘𝗦 ➟ <code>{Nombres}</code>\n\n🗂 <b>CATEGORIAS</b>\n\n<b>Registro 1: </b> <code>{libros}</code>\n\n<b>• Placa:</b> <code>{numeroPlaca}</code>\n<b>• Zona Registral:</b> <code>{zona}</code>\n\nRegistro 2: <code>{Registro}</code>\n\n• Dirección: <code>{direccion}</code>\n• Estado: <code>{estado}</code>\n\n"

                                        if contador == 5:
                                        
                                            bot.reply_to(message, f"<b>[#BLAKDATA_X🌩] - Datos Sunarp [VIP]</b>\n\n{guardar}\n<b>Credits :</b> <code>{valor_cred}</code>\nWanted for : <a href='tg://user?id={huserid}'>{usernombre}</a>", parse_mode="html")
                                            contador = 0
                                            guardar = ""
                                    if contador > 0:
                                        bot.reply_to(message, f"<b>[#BLAKDATA_X🌩] - Datos Sunarp [VIP]</b>\n\n{guardar}\n<b>Credits :</b> <code>{valor_cred}</code>\nWanted for : <a href='tg://user?id={huserid}'>{usernombre}</a>", parse_mode="html")
                                else:
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontró la informacion.", parse_mode="html")


                            else:

                                data = response.json()


                                respuesta = data['error']


                                if  respuesta == f"ELEMENTO NO VALIDO":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[❗️] DNI INVALIDO", parse_mode="html")

                                elif respuesta == "Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontró la informacion.", parse_mode="html")



                                else:


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>PORPIEDADES</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/pre] seguido de un número de  Numero 8 dígitos\n\n➜ EJEMPLO: [/pre 444444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")











@bot.message_handler(commands=["bitel","BITEL"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/bitel 975155013</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [PROPIEDADES] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)





                        if contador == 8 or contador == 9:
                            message0 = bot.send_message(message.chat.id,f"⏳Consultando ... {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"







                            num = f"{dni1}"
                            walter = len(num)

                            walter1 = f"{walter}"
                            print(walter1)


                        
                    
                            url = f"http://161.132.48.93:5000/api_bitel"


                            params = {
                                "token": "faCXvacYrJNje8I9",
                                "numero" : dni1,
                            }


                            response = requests.get(url, params=params)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
                                #data = json.loads(data_dict) 


                                
                                

                                respuesta = data.get('Resultados')
                                total_resultados = len(respuesta)
                                print("RESULTAODS :",total_resultados)


                                mensaje =""

                                primer_resultado =  respuesta[0]



                                dni = primer_resultado.get('dni','')
                                titular = primer_resultado.get('titular' ,'')
                                operador = "Bitel"
                                telefono = primer_resultado.get('numero','')
                                plan = primer_resultado.get('plan','')

                                print(f"- DNI : {dni} -> NUMERO : {telefono}")  
                                            
                                mensaje +=f"<b>1. Número de Teléfono: </b>\n\n"
                                mensaje +=f"<b>• DOCUMENTO →</b> <code>{dni}</code>\n"
                                mensaje +=f"<b>• TITULAR →</b> <code>{titular}</code>\n"
                                mensaje +=f"<b>• TELEFONO →</b> <code>{telefono}</code>\n"                                      
                                mensaje +=f"<b>• OPERADOR →</b> <code>{operador}</code>\n"
                                mensaje +=f"<b>• PLAN →</b> <code>{plan}</code>\n\n"




                                # Leer el JSON desde el archivo (CREDITOS)
                                recipient_id = message.from_user.id
                                consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                if 5000 <= drgon <= 50000:
                                    valor_cred = "♾"

                                else:
                                    valor_cred = drgon

                                #Servicio = "Numero_bitel"
                                #Comando = "/bitel"
                                #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)

                                

                                bot.reply_to(message, f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] - BITEL ONLINE</b>\n\n{mensaje}💰 Creditos : {valor_cred}\n🎖 Solicitado Por: <a href='tg://user?id={user_id}'>{usernombre}</a>", parse_mode="html")



                            else:

                                data = response.json()


                                respuesta = data['error']


                                if  respuesta == f"ELEMENTO NO VALIDO":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[❗️] DNI INVALIDO", parse_mode="html")

                                elif respuesta == "No hay informacion":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontró la informacion[bitel].", parse_mode="html")


                                elif respuesta == "Error en la consulta a la API":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️]  uops. Ocurrio un erro interno prueve /fono o /celx\n\n", parse_mode="html")








                                else:


                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                    # Enviar mensaje de error al chat de Telegra
                                    bot.reply_to(message,f"[❗️] <b>Opsitel</b> no está disponible en este momento", parse_mode="html")


                        else:
                            
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/bitel] seguido de un número de  Numero 9 dígitos\n\n➜ EJEMPLO: [/bitel 444444444]", parse_mode="html")
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")


@bot.message_handler(commands=["antpol","ANTPOL"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/antpol 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [antpol] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)





                        if contador == 8:

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"

                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"



                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("hacienod l consulta ")


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]

                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")   
                                

                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")



                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    apePaterno = respuesta["apePaterno"]
                                    apeMaterno = respuesta["apeMaterno"]
                                    preNombres = respuesta["preNombres"]


                                    foto_codificada = respuesta["foto"]
                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}0.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                        

                    
                                    
                                    




                    

                                    # Guardar la imagen en un archivo
                    
                                    
                                    
                    

                                    imagen_fondo = Image.open(f'ANTPOL/CERTIFICADO.JPG')
                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni1}0.jpg')
    
                                    # Ajusta el tamaño de la imagen superpuesta
                                    nuevo_tamano = (400,555) # especifica el tamaño deseado
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)

                                    # Pega la imagen superpuesta sobre la imagen de fondo
                                    posicion = (290, 950) # especifica la posición donde se pegará la imagen superpuesta
                                    imagen_fondo.paste(imagen_superpuesta, posicion)
    
                                    # Crea un objeto ImageDraw para dibujar sobre la imagen
                                    dibujar = ImageDraw.Draw(imagen_fondo)
    


                                    #PRIMER NOMBRE

                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"GSjhohAHhjoh425gf"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1810, 25)
            
                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


    
                                    #PRIMER NOMBRE

                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{dni1}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1000)
            
                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apePaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1110)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1210)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1310)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)
                    
                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"PERU"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1410)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"7821589"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1450, 1510)

                                    # Define la fuente del texto
                                    fuente2 = ImageFont.truetype("letras/arial.ttf", 40)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente2)


                                    from datetime import datetime
                                    # Obtener la fecha y hora actual
                                    fecha_hora_actual = datetime.now()

                                    fecha_hora_formateada = fecha_hora_actual.strftime("%d-%m-%Y %H:%M:%S")

                                    # Mostrar la fecha y hora actual
                                    print("Fecha y hora actual:", fecha_hora_formateada)


                                    # Define la ubicación y el texto a agregar
                                    texto1 = f"{fecha_hora_formateada}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (455, 1760)

                                    # Define la fuente del texto
                                    fuente2 = ImageFont.truetype("letras/arial.ttf", 28)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente2)






                                    # Guarda la imagen con el texto agregado
                                    imagen_fondo.save(f'ANTPOL/{dni1}.jpg')



                                    # Cargar la imagen
                                    img = Image.open(f'ANTPOL/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"ANTPOL/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'ANTPOL/{dni1}.jpg', 0, 0)

                                    #Guardar el archivo PDF
                                    pdf.save()

                                    # Leer el JSON desde el archivo (CREDITOS)

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)

                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon
                                    #Servicio = "RENIEC"
                                    #Comando = "/antpol"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
                                    #thumbnail sirve enviar el pdf con foto 

                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'ANTPOL/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] FICHA POLICIAL </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)


                                    ruta_imagen0 = f"FOTOS_RE/{dni2}0.jpg"
                                    ruta_imagen1 = f"ANTPOL/{dni1}.jpg"
                                    ruta_imagen2 = f"ANTPOL/{dni1}.pdf"



                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen1)
                                        os.remove(ruta_imagen2)
                                                                                
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")





                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                # Mensaje de error
                                error_message = f"📢 ¡Ups! El servicio de RENIEC no está disponible en este momento. Por favor, intenta nuevamente más tarde o prueba otro comando  con /cmds.⚠️ "

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/antpol] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/antpol 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"                    
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")

                    
        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")













@bot.message_handler(commands=["antjud","ANTJUD"])
def cmd_dni(message):

    dni1 = "".join(message.text.split()[1:2])
    user_id = message.from_user.id
    if not dni1:
        texto = '<b>[❗️]  Formatos Válidos :</b>\n\n'
        texto +=f'<code>/antjud 74123918</code>\n'


        bot.send_chat_action(message.chat.id, "typing")
        bot.reply_to(message, texto, parse_mode="html")

    else:
        user_id = message.from_user.id
        busqueda_id = consulta_si_exite_el_id(user_id)
        #paso dos validar
        if busqueda_id:






            datos_ids = cargar_datos_usuarios_baneados()
            # ID a verificar
            id_a_verificar = f"{user_id}"

            # Verificar si el ID está en los datos cargados desde el archivo JSON
            if id_a_verificar in datos_ids:
                bot.reply_to(message, "❰👺❱ Lamentamos informarle que su acceso ha sido restringido. Por favor, comuníquese con el administrador del grupo para obtener más detalles.")
                return
        


            busqueda = consulta_si_exite_el_id(user_id)
            plan = busqueda[3]
            
            creditos = busqueda[4]
            creditos = int(creditos)
            antpam = busqueda[5]
            antpam = int(antpam)
            caduca = busqueda[8] if len(busqueda) > 8 else ""
        


            comand = "/dnif"
            validar =  comando_si_tiene_accesos(plan,comand,caduca)
            val = validar

            print(val)



            if not val:
                markup1 = types.InlineKeyboardMarkup(row_width= 3)
                a1= InlineKeyboardButton("💰Comprar creditos aqui💰",url="https://t.me/Dev_MRX00" )
                markup1.add(a1)
                bot.reply_to(message, f"[⚠] Se requiere un rango mínimo de GOLD, HAXER o superior para acceder a este comando.", reply_markup=markup1 , parse_mode="html")
                return




            global ultima_vez

            # Obtener el ID del usuario que envió el mensaje
            user_id = message.from_user.id
    
            # Obtener el tiempo actual en segundos desde la época de Unix
            tiempo_actual = time.time()
    
            # Verificar si ha pasado suficiente tiempo desde la última vez que se usó el comando
            if user_id in ultima_vez and tiempo_actual - ultima_vez[user_id] < antpam:
                # Aún no ha pasado suficiente tiempo
                segundos_restantes = int(antpam - (tiempo_actual - ultima_vez[user_id]))
                bot.reply_to(message, f"❰⏳❱ ANTI-SPAM - INTENTA DESPUES DE {segundos_restantes} SEGUNDOS.")
            else:

                # Actualizar la última vez que se usó el comando para este usuario
                ultima_vez[user_id] = tiempo_actual
                print(f"Consultando [antjud] {dni1}")


                user_id=message.from_user.id
                hfirst_name=message.from_user.first_name
                huserid=message.from_user.id
                usernombre= f"{hfirst_name}"
                

            

                
                #print(filename)
                creditos_disponibles = True

                busqueda = consulta_si_exite_el_id(user_id)

                if busqueda:
                    


                    plan = busqueda[3]
                    creditos = busqueda[4]
                    creditos = int(creditos)
                    antpam = busqueda[5]
                    caduca = busqueda[8] if len(busqueda) > 8 else ""

                    creditos = str(creditos)
                    if creditos == "0" or creditos.startswith("-"):

                        creditos_disponibles = False



                if creditos_disponibles:
                    busqueda = consulta_si_exite_el_id(user_id)
                    creditos = busqueda[4]
                    creditos = int(creditos)

                    drgon = int(creditos) - 5



                    if drgon < 0:
                        # Si no hay suficientes créditos
                        markup1 = InlineKeyboardMarkup(row_width= 3)
                        a1= InlineKeyboardButton("🔥Comprar aqui🔥",url="https://t.me/Dev_MRX00" )
                        a2= InlineKeyboardButton("Unete a nuestro grupo publico 🔥",url="https://t.me/+6LVDDgEHWStlMTQx" )
                        markup1.add(a1).row(a2)
                        bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No tienes suficientes créditos para la consulta., use /buy para conocer nuestros planes y precios.", reply_markup=markup1 , parse_mode="html")
                    
                    
                    else:
                        numero = f"{dni1}"
                        contador = len(numero)





                        if contador == 8:

                            message0 = bot.send_message(message.chat.id,f"❰🤖❱ 𝗖𝗢𝗡𝗦𝗨𝗟𝗧𝗔𝗡𝗗𝗢 ➟ {dni1}", parse_mode="html")
                            huserid=message.from_user.id
                            hfirst_name=message.from_user.first_name
                            huserid=message.from_user.id
                            usernombre= f"{hfirst_name}"



    

                            url = f"http://161.132.48.93:5000/api/reniec_buscar?token=faCXvacYrJNje8I9&dni={dni1}"
 


                            headers = {
                            "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
                            "accept-language": "es-419,es;q=0.9",
                            "cache-control": "max-age=0",
                            "sec-ch-ua": "\"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"114\", \"Google Chrome\";v=\"114\"",
                            "sec-ch-ua-mobile": "?0",
                            "sec-ch-ua-platform": "\"Windows\"",
                            "sec-fetch-dest": "document",
                            "sec-fetch-mode": "navigate",
                            "sec-fetch-site": "none",
                            "sec-fetch-user": "?1",
                            "upgrade-insecure-requests": "1"
                            }
                            print("hacienod l consulta ")


                            response = requests.get(url, headers=headers)
                            print(response)
                            status = response.status_code
                        

                            if response.status_code == 200:
                                data = response.json()
    
                                respuesta = data['Respuesta'][0]


                                if  respuesta == f"no se encuentra registrado en la Base de Datos de Reniec":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] No se encontro el dni en planilla", parse_mode="html")

                                elif respuesta == f"Reniec OFF":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"⚠️ EL SERVICIO DE RENIEC ESTÁ EN MANTENIMIENTO", parse_mode="html")

                                elif respuesta == f"ERROR EN LA RESPUESTA":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado o datos incompletos", parse_mode="html")

                                elif respuesta == f"ERRO DEL SERVIDOR":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[ 💢 ] Ocurrió un error inesperado el servidor no responde", parse_mode="html")   
                                

                                elif respuesta == "dni cancelado":
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                    bot.reply_to(message,f"[⚠️] DNI Cancelado en RENIEC ", parse_mode="html")



                                else:
                                    respuesta = data['Respuesta'][0]
                        
                                    nuDni = respuesta["nuDni"]
                                    apePaterno = respuesta["apePaterno"]
                                    apeMaterno = respuesta["apeMaterno"]
                                    preNombres = respuesta["preNombres"]


                                    foto_codificada = respuesta["foto"]
                                    # Guardar la imagen en un archivo con ruta dinámica
                                    dni2 = f"{dni1}"  # Valor de ejemplo para dni1
                                    ruta_archivo = f"FOTOS_RE/{dni2}.jpg"  # Ruta y nombre de archivo con variable dni1
                                    with open(ruta_archivo, "wb") as archivo:
                                        archivo.write(base64.b64decode(foto_codificada))

                        



                                    imagen_fondo = Image.open(f'ANTJUD/certificado_pj1.jpg')

                                    imagen_superpuesta = Image.open(f'FOTOS_RE/{dni1}.jpg')


                                    nuevo_tamano = (450,600)
                                    imagen_superpuesta = imagen_superpuesta.resize(nuevo_tamano)
                                    posicion = (300, 1200)
                                    imagen_fondo.paste(imagen_superpuesta, posicion)
    
                                    dibujar = ImageDraw.Draw(imagen_fondo)

                                    texto1 = f"{apePaterno}"
                                    ubicacion1 = (900, 1880)

                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 70)

                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #APELLDIO MATERNO

                                    texto1 = f"{apeMaterno}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (2550, 1880)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #APELLDIO MATERNO

                                    texto1 = f"{preNombres}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1600, 2230)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)



                                    #DNI

                                    texto1 = f"{nuDni}"
                                    #y=costado ,x arriba pa abajo
                                    ubicacion1 = (1550, 2500)

                                    # Define la fuente del texto
                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 70)

                                    # Agrega el texto a la imagen
                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)

                                    
                                    # Obtener la fecha actual
                                    fecha_actual = datetime.now()

                                    # Extraer el día, mes y año
                                    dia_actual = fecha_actual.day
                                    mes_actual = fecha_actual.month
                                    año_actual = fecha_actual.year
                                    
                                    texto1 = f"{dia_actual}/{mes_actual}/{año_actual}"
                                    ubicacion1 = (810, 4775)

                                    fuente1 = ImageFont.truetype("letras/arialbd.ttf", 50)

                                    dibujar.text(ubicacion1, texto1, fill=(0, 0, 0), font=fuente1)







                                    imagen_fondo.save(f'ANTJUD/{dni1}.jpg')




                                    img = Image.open(f'ANTJUD/{dni1}.jpg')

                                    # Crear el archivo PDF
                                    pdf = canvas.Canvas(f"ANTJUD/{dni1}.pdf", pagesize=img.size)

                                    # Añadir la imagen al archivo PDF
                                    pdf.drawImage(f'ANTJUD/{dni1}.jpg', 0, 0)

                                    # Guardar el archivo PDF
                                    pdf.save()



                                    # Leer el JSON desde el archivo (CREDITOS)

                                    recipient_id = message.from_user.id
                                    consumo = actulizar_creditos_consumidos(drgon,recipient_id)


                                    if 5000 <= drgon <= 50000:
                                        valor_cred = "♾"

                                    else:
                                        valor_cred = drgon
                                    #Servicio = "RENIEC"
                                    #Comando = "/antjud"
                                    #guardar_registro_de_acceso(huserid,dni1,drgon, plan, status,Servicio,Comando)
                                    hfirst_name=message.from_user.first_name
                                    huserid=message.from_user.id
                                    usernombre= f"{hfirst_name}"
                                    bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)


                                    #thumbnail sirve enviar el pdf con foto 

                                    thumbnail_path = 'FOTOS_INICIO/miniatura.jpg'
                                    thumbnail = open(thumbnail_path, 'rb')
                                    document = open(f'ANTJUD/{dni1}.pdf', 'rb')
                                    bot.send_document(message.chat.id , document=document ,caption=f"<b>[#𝔹𝕃𝔸𝕂_𝔻𝔸𝕋𝔸_𝕏🌩] FICHA JUDICIAL </b>\n\n"
                                                                                                    f"<b>DNI</b> ➟ <code>{dni1}</code>\n"
                                                                                                    f"<b>NOMBRES</b> ➟ <code>{preNombres}</code>\n"
                                                                                                    f"<b>AP PATERNO</b> ➟ <code>{apePaterno}</code>\n"
                                                                                                    f"<b>AP MATERNO</b> ➟ <code>{apeMaterno}</code>\n\n"
                                                                                                    f"<b>💰 Creditos :</b>  <code>{valor_cred}</code>\n"
                                                                                                    f"<b>🎖 Solicitado Por :</b> <a href='tg://user?id={huserid}'>{usernombre}</a>", 
                                                                                            parse_mode="html",reply_to_message_id=message.message_id,thumb=thumbnail)


                                    ruta_imagen0 = f"FOTOS_RE/{dni2}.jpg"
                                    ruta_imagen4 = f"ANTJUD/{dni1}.jpg"
                                    ruta_imagen5 = f"ANTJUD/{dni1}.pdf"

                                    if os.path.exists(ruta_imagen0):
                                        # Eliminar el archivo
                                        os.remove(ruta_imagen0)
                                        os.remove(ruta_imagen4)
                                        os.remove(ruta_imagen5)                                                                                  
                                        print(f"Archivo {ruta_imagen0} eliminado con éxito.")
                                    else:
                                        print(f"El archivo {ruta_imagen0} no existe.")



                            else:
                                bot.delete_message(chat_id=message.chat.id, message_id=message0.message_id)
                                
                                # Mensaje de error
                                error_message = f"📢 ¡Ups! El servicio de RENIEC no está disponible en este momento. Por favor, intenta nuevamente más tarde o prueba otro comando  con /cmds.⚠️ "

                                                        # Enviar mensaje de error al chat de Telegram
                                bot.send_message(message.chat.id, error_message, parse_mode="html")

                        else:
                            bot.reply_to(message,f"[❗️] Uso incorrecto, utiliza [/antjud] seguido de un número de DNI de 8 dígitos\n\n➜ EJEMPLO: [/antjud 44444444]", parse_mode="html")
                else:
                    huserid=message.from_user.id
                    hfirst_name=message.from_user.first_name
                    huserid=message.from_user.id
                    usernombre= f"{hfirst_name}"                    
                    bot.reply_to(message,f"[ ❌ ] Estimado <a href='tg://user?id={huserid}'>{usernombre}</a>, No cuenta con CRÉDITOS o MEMBRESIA activa, use /buy para conocer nuestros planes y precios.", parse_mode="html")


                


        else:
            bot.reply_to(message,"𝗡𝗼 𝘀𝗲 𝗲𝗻𝗰𝘂𝗲𝗻𝘁𝗿𝗮 𝗥𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗱𝗼, 𝗨𝘀𝗲 /register 𝗽𝗮𝗿𝗮 𝗽𝗼𝗱𝗲𝗿 𝗿𝗲𝗴𝗶𝘀𝘁𝗿𝗮𝗿𝘀𝗲.🔥.",parse_mode="html")










if __name__ == '__main__':
    global huserid



    


    # Diccionario para almacenar la última vez que se usó el comando para cada usuario
    ultima_vez = {}

    try:
        print("______________BOT INICIADO__________")
        try:
            bot.remove_webhook()
        except Exception:
            pass
        # Busca esto al final de tu archivo:
        bot.infinity_polling(timeout=20, long_polling_timeout=10)
        


        
        
        #Esto hace que el bot esté siempre activo y escuchando actualizaciones de Telegram
    except Exception as e:
        print("Ha ocurrido un error:", e)



