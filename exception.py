try:
    a=int(input("enter a number"))
    b=int(input("enter another number"))
    res=a/b
except ZeroDivisionError as e:
    print(e)
except ValueError as e:
    print(e)
else:
    print("result:",res)
finally:
    print("calculation completed successfully")