import psycopg2
from psycopg2 import Error

def create_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="meubanco",
            user="postgres",
            password="james123",
            port="5432",
        )
        print("Connected to PostgreSQL database")
        return conn
    except Error as e:
        print("Erro ao conecting to postgreSQL DATABASE :", e)
        return None

def create_table(conn):
    try:
        cursor = conn.cursor()
        user_table = """
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                first_name VARCHAR(100) NOT NULL,
                last_name VARCHAR(100) NOT NULL,
                email VARCHAR(255) NOT NULL UNIQUE
            );
        """
        addresses_table = """
            CREATE TABLE IF NOT EXISTS addresses (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL,
                street VARCHAR(255) NOT NULL,
                number VARCHAR(50) NOT NULL,
                zip_code VARCHAR(20) NOT NULL,
                latitude VARCHAR(50) NOT NULL,
                longitude VARCHAR(50) NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id)
                    ON DELETE CASCADE
                    ON UPDATE NO ACTION
            );
        """
        cursor.execute(user_table)
        cursor.execute(addresses_table)
        conn.commit()
        print("as tabelas foram criadas com sucessos")
    except Error as e:
        print("erro ao criar as tabelas", e)

def insert_user(conn, user):
    sql = """
        INSERT INTO users(first_name, last_name, email)
        VALUES(%s, %s, %s) RETURNING id;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql, user)
        user_id = cursor.fetchone()[0]
        conn.commit()
        return user_id
    except Error as e:
        print("Error inserting user ", e)
        return None

def insert_addresses(conn, addresses):
    sql = """
        INSERT INTO addresses(user_id, street, number, zip_code, latitude, longitude)
        VALUES(%s, %s, %s, %s, %s, %s) RETURNING id;
    """
    try:
        cursor = conn.cursor()
        cursor.execute(sql, addresses)
        addresses_id = cursor.fetchone()[0]
        conn.commit()
        return addresses_id
    except Error as e:
        print("Error inserting addresses ", e)
        return None

def get_user_with_addresses(conn, user_id):
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
        if user is None:
            return None

        cursor.execute("SELECT * FROM addresses WHERE user_id=%s", (user_id,))
        addresses = cursor.fetchall()

        user_data = {
            "id": user[0],
            "first_name": user[1],
            "last_name": user[2],
            "email": user[3],
            "addresses": []
        }
        for addr in addresses:
            addresses_data = {
                "id": addr[0],
                "street": addr[1],
                "number": addr[2],
                "zip_code": addr[3],
                "latitude": addr[4],
                "longitude": addr[5]
            }
            user_data["addresses"].append(addresses_data)

        return user_data
    except Error as e:
        print(f"Error retriceiving user data", e)
        return None

def main():
    conn = create_connection()
    if conn is None:
        return 
    
    create_table(conn)


    while True:

        print("\n Menu")
        print("1-cadastrar os usuarios")
        print("2-cadastrar os enderecos")
        print("3- consultar os usuarios")
        print("0 - Sair ")

        opcao=input("Escolha uma opcao")

        if opcao=="1":
           first=input("Primeiro Nome")
           last=input("sobre Nome")
           email=input("Email")

           user_id=insert_user(conn,(first,last,email))

           if user_id:
              print(f"usuario cadastrados com id {user_id}")

        elif opcao=="2":
             user_id=int(input("ID do usuarios"))
             street=input("Rua")
             number=input("Numero")
             zip_code=input("Cep")
             latitude=input("Latitude")
             longitude=input("Longitude")

             address_id=insert_addresses(conn,(user_id,street,number,zip_code,latitude,longitude))
             if address_id:
                print(f"Enderecos cadastrados com o id {address_id}")


        elif opcao=="3":
             user_id=int(input("ID do usuario para o consulta"))
             user_data=get_user_with_addresses(conn,user_id)
             if user_data:
                print(f"\n {user_data['first_name']} {user_data['last_name']}")
                print(f"{user_data['email']}")
                print("enderecos")

                for addr in user_data["addresses"]:
                    print(f"{addr['street']} {addr['number']} {addr['zip_code']}")
                    print(f"Coordenadas ({addr['latitude']},{addr['longitude']})")

             else:
              print("os usuarios nao sao encontradas ")

        elif opcao=="0":
          conn.close()
        print("a conexao com o banco de dados encerrado")
        break 
    else:
     print("opcao invalida")



if __name__ == '__main__':
    main()

