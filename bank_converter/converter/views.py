from django.shortcuts import render
from django.http import HttpResponse
import datetime
import unidecode

def convertir(s, c):
    mayusculas = s.upper()
    sin_acentos = unidecode.unidecode(mayusculas)
    return sin_acentos.ljust(c)

def converter_view(request):
    if request.method == 'POST' and request.FILES.get('archivo'):
        archivo = request.FILES['archivo']

        # Generate filename
        now = datetime.datetime.now()
        dias = ["Domingo", "Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado"]
        meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        filename = f"{dias[now.weekday()]}_{now.day}_de_{meses[now.month - 1]}_{now.strftime('%H-%M')}.txt"

        # Process file
        contenido_procesado = []
        try:
            # Assuming the file is encoded in latin-1 or similar
            lista_cuentas = archivo.read().decode('latin-1').splitlines()
            if len(lista_cuentas) > 1:
                lista_cuentas.pop(0) # Remove header
                lista_cuentas.pop(-1) # Remove footer
            else:
                # Handle files with less than 2 lines
                lista_cuentas = []

            for fila in lista_cuentas:
                cols = fila.split(";")
                if len(cols) > 4:
                    sucursal = f"{int(cols[3]):03d}"
                    apellidos = convertir(cols[2], 32)
                    nombres = convertir(cols[1], 32) # Corrected index for names
                    fecha = f"{int(cols[4]):010d}"

                    linea = f"{sucursal}{apellidos}{nombres}{fecha}"
                    contenido_procesado.append(linea)

        except UnicodeDecodeError:
            # Handle file encoding errors
            return HttpResponse("Error: El archivo tiene una codificación de caracteres no válida.", status=400)
        except Exception:
            # Handle other potential errors in file processing
            return HttpResponse("Error procesando el archivo.", status=500)

        # Create response
        response_content = "\n".join(contenido_procesado)
        response = HttpResponse(response_content, content_type='text/plain')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        return response

    return render(request, 'index.html')
