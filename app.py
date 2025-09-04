from flask import Flask, jsonify, request
from flask_cors import CORS
from socket import gethostbyname, gethostname
from Utils.miniBoard import Mini
from Utils.Statistics import Statistics
import pandas as pd

app = Flask(__name__)
CORS(app)

mini = Mini()
stats = Statistics()

@app.route('/testroute', methods=['GET'])
def testroute():
    return jsonify({
        'user': 'clankau',
        'word': 'dog'
    })

@app.route('/generate_grid', methods=['GET'])
def generate_grid():
    mini.re_init()
    mini.generate_grid()
    return jsonify(mini.jsonify())

@app.route('/getStatistics', methods=['GET'])
def getStatistics():
    data = request.get_json()
    print(data)
    action = data['action']
    match action:
        case 'get single word stats':
            chosenWord = data['word']
            stats.singleWord(chosenWord)
        case 'most common words':
            print("most common word")
    return({
        'success': True
    })

if __name__ == '__main__':
    # host_address = gethostbyname(gethostname())
    host_address = '127.0.0.1'
    app.run(host=host_address, port=5000, debug=True)