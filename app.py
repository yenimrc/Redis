from flask import Flask, render_template, request, redirect, url_for, flash
import redis

app = Flask(__name__)
app.secret_key = "clave_secreta"  


r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/listar', methods=['GET', 'POST'])
def listar():
    if request.method == 'POST':
        objeto = request.form.get('objeto')
        keys = r.keys(f"{objeto}:*")
        datos = {key: r.hgetall(key) for key in keys}
        return render_template('listar.html', objeto=objeto, datos=datos)
    return render_template('listar.html', datos=None)

@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    if request.method == 'POST':
        objeto = request.form.get('objeto')
        id_objeto = request.form.get('id_objeto')
        key = f"{objeto}:{id_objeto}"

        campos = request.form.getlist('campo_nombre[]')
        valores = request.form.getlist('valor_nombre[]')

        if campos and valores and len(campos) == len(valores):
            mapping = {campo: valor for campo, valor in zip(campos, valores)}
            r.hset(key, mapping=mapping)
            flash(f"Registro '{key}' agregado correctamente.", "success")
            return redirect(url_for('index'))
        else:
            flash("Debe ingresar al menos un campo y un valor.", "warning")
            return redirect(url_for('index'))

    return render_template('agregar.html')


@app.route('/eliminar', methods=['POST'])
def eliminar():
    key = request.form.get('key')
    if r.exists(key):
        r.delete(key)
        flash(f"Registro '{key}' eliminado correctamente.", "success")
    else:
        flash(f"No se encontró el registro '{key}'.", "danger")
    return redirect(url_for('listar'))

@app.route('/modificar/<key>', methods=['GET', 'POST'])
def modificar(key):
    if not r.exists(key):
        flash(f"No existe el registro '{key}'.", "danger")
        return redirect(url_for('listar'))

    if request.method == 'POST':
        nuevos_campos = {k: v for k, v in request.form.items() if k and v}
        r.hset(key, mapping=nuevos_campos)
        flash(f"Registro '{key}' modificado correctamente.", "success")
        return redirect(url_for('listar'))

    data = r.hgetall(key)
    return render_template('modificar.html', key=key, data=data)

if __name__ == '__main__':
    app.run(debug=True)