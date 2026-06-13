from flask import Flask, render_template, jsonify
import pandas as pd
import plotly.express as px
import plotly.utils
import json
from datetime import datetime

app = Flask(__name__)

# Baca data unsur kimia
df = pd.read_csv('data/data_unsur_kimia.csv')
df['jari_jari_atom'] = pd.to_numeric(df['jari_jari_atom'], errors='coerce')
df['elektronegativitas'] = pd.to_numeric(df['elektronegativitas'], errors='coerce')
df['titik_leleh'] = pd.to_numeric(df['titik_leleh'], errors='coerce')

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/statistik')
def statistik():
    total_unsur = len(df)
    rata_jari = df['jari_jari_atom'].mean()
    
    unsur_tertinggi = df.loc[df['elektronegativitas'].idxmax(), 'unsur'] if df['elektronegativitas'].notna().any() else "Tidak ada"
    golongan_terbanyak = df['golongan'].mode()[0] if not df['golongan'].mode().empty else "Tidak ada"
    
    return jsonify({
        'total_unsur': total_unsur,
        'rata_jari_jari': f"{rata_jari:.1f} pm",
        'unsur_terelektronegatif': unsur_tertinggi,
        'golongan_terbanyak': golongan_terbanyak,
        'last_update': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route('/api/grafik')
def grafik():
    fig1 = px.bar(df, x='unsur', y='jari_jari_atom', color='periode',
                  title='Jari-jari Atom per Unsur',
                  labels={'jari_jari_atom': 'Jari-jari Atom (pm)', 'unsur': 'Unsur'})
    
    df_filtered = df[df['elektronegativitas'].notna()]
    fig2 = px.scatter(df_filtered, x='massa_atom', y='elektronegativitas', 
                      text='unsur', size='jari_jari_atom',
                      title='Korelasi Elektronegativitas vs Massa Atom',
                      labels={'massa_atom': 'Massa Atom (u)', 'elektronegativitas': 'Elektronegativitas'})
    
    golongan_count = df['golongan'].value_counts().reset_index()
    golongan_count.columns = ['golongan', 'jumlah']
    fig3 = px.pie(golongan_count, values='jumlah', names='golongan',
                  title='Distribusi Unsur Berdasarkan Golongan')
    
    return jsonify({
        'grafik_jari_jari': json.dumps(fig1, cls=plotly.utils.PlotlyJSONEncoder),
        'grafik_elektronegativitas': json.dumps(fig2, cls=plotly.utils.PlotlyJSONEncoder),
        'grafik_golongan': json.dumps(fig3, cls=plotly.utils.PlotlyJSONEncoder)
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
