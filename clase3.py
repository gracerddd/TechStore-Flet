
print("=== Elige un companero ===")

companero = input("Elige tu compañero (dragon, lobo o aguila): ")

if companero == "dragon":
    print("Tu compañero puede lanzar fuego")

elif companero == "lobo":
    print("Tu compañero puede rastrear enemigos")

elif companero == "aguila":
    print("Tu compañero puede observar desde el cielo")

else:
    print("Ese compañero no está disponible")



# Ejercicio de estatura

estatura = float(input("ingrese su estatura: "))
if estatura >= 1.48:
    edad = int(input("ingrese su edad: "))
    if edad >= 12:
        print("puedes ingresar a la montana rusa")
    else:
        print ("debes ingresar acompanada de un adulto") 
else:
    print("no cuentas con la estatura minima")  

# ejercicio de Compra de entrada

dinero = int(input("¿cuanto dinero tienes?: "))

if dinero >= 4000:

    compra = input("¿Deseas comprar la entrada?(si/no): ")

    if compra == "si":
        dinero = dinero - 4000

        print("Entrada comprada")
        print("Tu cambio es:", dinero)

    else:
        print("Compra cancelada")

else:
    print("No tienes suficiente dinero para la entrada")

    

      