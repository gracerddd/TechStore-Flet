#ejercicio 1 el parque

edad = int(input("ingrese su edad: "))

if edad >= 10:
    horas = int(input("¿cuantas horas desea permanecer? (1 o 2): "))

    if horas == 1:
        print("debe pagar ₡2500")
    elif horas == 2:
        print("debe pagar ₡4000")
    else:
        print("solo puede seleccionar 1 o 2 horas")
else:
    print("no cumple con la edad mínima")

#ejercicio 2 cine

tipo_pelicula = input("¿que tipo de película desea ver? (normal / 3d): ")

if tipo_pelicula == "3d":
    asiento = int(input("seleccione tipo de asiento (1 - Normal, 2 - Premium): "))

    if asiento == 1:
        print("entrada 3D normal: ₡4500")
    elif asiento == 2:
        print("entrada 3D Premium: ₡6000")
    else:
        print("tipo de asiento no disponible")
else:
    print("entrada normal: ₡3500")

#ejercicio 3 clasificacion de notas

nota = float(input("Ingrese la calificacion (0 a 100): "))

if nota < 60:
    print("Reprobado")

elif nota >= 60 and nota <= 79:
    print("Aprobado")
    if nota < 70:
        print("Aprobado con lo justo")
    else:
        print("Aprobado con buena nota")

else:  # aquí ya se sabe que nota >= 80
    print("Excelente")
    if nota >= 90:
        print("Felicidades, tienes una calificación excelente")