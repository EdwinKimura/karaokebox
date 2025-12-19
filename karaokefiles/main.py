###ATENCAO SOFTWARE PATENTEADO KARAOKEBOX, SUA COMERCIALIZACAO###
###INDEVIDA SERA COBRADO PATENTES PARA O PROPRIETARIO KARAOKEBOX EM###
###DIREITO POR LEI DE PROPRIEDADE INTELECTUAL, EVITE TRANSTORNOS.###

from PyQt5 import QtCore, QtGui, QtWidgets, QtMultimedia, QtTest
from PyQt5.QtWidgets import (
    QDialog,
    QWidget,
    QApplication,
    QShortcut,
    QGraphicsScene,
    QGraphicsTextItem,
    QGraphicsView,
    QGraphicsDropShadowEffect,
    QMainWindow,
)
from PyQt5.QtCore import QObject, pyqtSignal
from datetime import datetime as datetime_, timedelta, date
import configparser 
from teste import Ui_MainWindow
import threading 
import sys
import os
from time import sleep
import random
import playsound
import platform
#import pyautogui


# SETAR TECLAS
tecla_pular = 'Q'
tecla_credito = 'C'
tecla_limpar = 'U'
tecla_menu = 'E'
tecla_aumentar_volume = 'M'
tecla_diminuir_volume = 'N'
tecla_enter = 16777221
tecla_backspace = 16777219
tecla_fechar = 16777216
path = os.getcwd() + '/'


# SETAR CONF
caminho_para_videos = path + 'videos'
nota_final = True
gratis_nota_maxima = False
modo_credito = True
salvar_credito = True
sortear_brinde = 0
nota_minima = 1 # 1 == 10, 2 == 20
pulso = 1


# SETAR ESTADO DOS CRÉDITOS
creditos_na_maquina = 0
total_reais = 0


# SETAR ESTADO DOS BRINDES
numero_de_brindes_retirados = 0
contador = 0


# if date(2022, 8, 20) < date.today():
#     quit()


def qWait(t):
    end = datetime_.now() + timedelta(milliseconds=t)
    while datetime_.now() < end:
        QtCore.QCoreApplication.processEvents()

QtTest.QTest.qWait = qWait


def on_caps():
    pass
    #pyautogui.press('capslock')


def text_molde(artista='', musica='', inicio=''):
    return f'<html><head></head><body><p><span style="font-weight:600;">{musica}<br>{artista}<br>{inicio}</span></p></body></html>'


def replace_musica(string):
    string = string.replace('Musica=', 'Música: ').replace('musica=', 'Música: ').replace('música=', 'Música: ')
    return string


def replace_cantor(string):
    string = string.replace('Artista=', 'Cantor: ').replace('artista=', 'Cantor: ')
    return string

def replace_inicio(string):
    string = string.replace('Inicio=', 'Inicio: ').replace('inicio=', 'inicio: ')
    return string


class setConf():
    def __init__(self):
        self.configParser = None
        self.setor1 = 'teclas'
        self.setor2 = 'conf'


    def create(self):
        if os.path.isfile(path + 'config/config.txt'):
            pass
        else:
            if not os.path.exists(path + 'config'):
                os.mkdir('config')

            with open('config/config.txt', 'a+') as arq:
                arq.write('')


    def read(self):
        self.configParser = configparser.ConfigParser()
        self.configFilePath = path + 'config/config.txt'
        self.configParser.read(self.configFilePath)


    def write(self):
        with open('config/config.txt', 'w') as t:
            self.configParser.write(t)
            t.close()
 

    def verify_items_teclas(self):
        if not self.setor1 in self.configParser.sections():
            self.configParser[self.setor1] = {}

        list_items = [x for x in self.configParser[self.setor1]]
        new_items = ['tecla_fechar', 'tecla_pular', 'tecla_credito', 'tecla_menu', 'tecla_aumentar_volume','tecla_diminuir_volume', 'tecla_limpar', 'tecla_enter', 'tecla_backspace']

        for x in new_items:
            if not x in list_items:
                self.configParser[self.setor1][x] = ''


    def verify_items_conf(self):
        if not self.setor2 in self.configParser.sections():
            self.configParser[self.setor2] = {}

        list_items = [x for x in self.configParser[self.setor2]]
        new_items = ['caminho_para_videos', 'nota_final', 'salvar_credito', 'sortear_brinde', 'gratis_nota_maxima', 'modo_credito', 'nota_minima', 'pulso']

        for x in new_items:
            if not x in list_items:
                self.configParser[self.setor2][x] = ''


    def verify(self):
        self.verify_items_teclas()
        self.verify_items_conf()
        self.write()


    def get_values(self, setor, chave):
        """ Função responsável por pegar a configuração de uma chave no config.txt e setar numa variável """

        if len(self.configParser.get(setor, chave)) > 0:
            exec(f"""
try:
    keyzinha = int(self.configParser.get(setor, chave))
    globals()[chave] = keyzinha
except:
    globals()[chave] = self.configParser.get(setor, chave)
            """) 


    def update_variable(self):
        """
        Essa função itera sobre strings referentes as chaves do arquivo de configuração, e então usa 
        a função "get_values" para setar as configurações numa variável
        """

        teclas_items = ['tecla_fechar', 'tecla_pular', 'tecla_menu', 'tecla_aumentar_volume', 'tecla_diminuir_volume', 'tecla_credito', 'tecla_limpar', 'tecla_enter', 'tecla_backspace']
        conf_items = ['caminho_para_videos', 'nota_final', 'salvar_credito', 'sortear_brinde', 'gratis_nota_maxima', 'modo_credito', 'nota_minima', 'pulso']
        [self.get_values(self.setor1, x) for x in teclas_items]
        [self.get_values(self.setor2, x) for x in conf_items]


class Fila():
    def __init__(self):
        self.lista = []

    def add(self, indice):
        self.lista.append(indice)

    def remove(self, indice):
        self.lista.remove(indice)


class Catalogo():
    def __init__(self, MainWindow):
        self.chave_artista = ['Artista', 'ARTISTA', 'artista']
        self.chave_arquivo = ['arquivo', 'Arquivo', 'ARQUIVO']
        self.chave_musica = ['Musica', 'Música', 'MUSICA', 'MÚSICA']


        self.artista = None
        self.musica = None
        self.arquivo = None

        self.configParser = configparser.ConfigParser(strict=False)
        if os.path.isfile(path + 'catalogo/dados.txt'):
            self.configFilePath = path + 'catalogo/dados.txt'
        else:
            self.configFilePath = path + 'catalogo/' + os.listdir('catalogo')[0]            
        self.configParser.read(self.configFilePath, encoding='utf-8')

        self.MainWindow = MainWindow


    def search(self, ordem):
        artista = ''
        musica = ''
        arquivo = ''
        

        self.artista = artista
        self.musica = musica
        self.arquivo = arquivo

        if ordem in self.configParser:
            
            for x in self.chave_artista:
                if x in self.configParser[ordem]:
                    artista = self.configParser[ordem][x]

            for x in self.chave_musica:
                if x in self.configParser[ordem]:
                    musica = self.configParser[ordem][x]

            for x in self.chave_arquivo:
                if x in self.configParser[ordem]:
                    arquivo = self.configParser[ordem][x]


        if len(artista) > 0 and len(musica) > 0 :
            self.MainWindow.existe = True
            text = text_molde('Cantor: ' + artista, 'Música: ' + musica)
        else:
            self.MainWindow.existe = False
            text = "<html><head/><body><p><span style=\" font-weight:600;\">Música:<br/>Cantor:</span></p></body></html>"
            
        return text, 1


class TXT():
    def __init__(self, *args, **kwargs):
        self.configParser = configparser.ConfigParser()
        self.configFilePath = path + 'config/config.txt'
        self.configParser.read(self.configFilePath, encoding='utf-8')


    def write(self):
        with open('config/config.txt', 'w') as t:
            self.configParser.write(t)
            t.close()


    def get_values(self, setor, chave):
        if len(self.configParser.get(setor, chave)) > 0:
            exec(f"globals()[chave] = self.configParser.get(setor, chave)") 


class Caixa(TXT):
    def __init__(self, MainWindow):
        super().__init__(self)
        if not "creditos" in self.configParser.sections():
            self.configParser["creditos"] = {}

        if not "brindes" in self.configParser.sections():
            self.configParser["brindes"] = {}

        lista_creditos = [x for x in self.configParser["creditos"]]
        lista_brindes = [x for x in self.configParser["brindes"]]
        items_creditos = ['creditos_na_maquina', 'total_reais']
        items_brindes = ['numero_de_brindes_retirados', 'contador']


        for x in items_creditos:
            if not x in lista_creditos:
                self.configParser['creditos'][x] = ''

        for x in items_brindes:
            if not x in lista_brindes:
                self.configParser['brindes'][x] = ''
        self.write()

        [self.get_values('creditos', x) for x in items_creditos]
        [self.get_values('brindes', x) for x in items_brindes]
        
        self.credito = int(creditos_na_maquina)
        self.reais = int(total_reais)
        self.numero_de_brindes_retirados = int(numero_de_brindes_retirados)
        self.contador = int(contador)
        self.MainWindow = MainWindow


    def add(self):
        self.credito += int(pulso)
        self.reais += 1
        self.contador += 1

        if not int(sortear_brinde) == 0:
            if self.contador >= (int(sortear_brinde) * 25):
                self.MainWindow.stackedWidget.setCurrentIndex(4)
                # MUSICA DO JHON CENA
                self.som_brinde = threading.Thread(target=self.MainWindow.song_brinde, name='brinde_song', daemon=True)
                self.som_brinde.start()

                self.contador = 0
                self.numero_de_brindes_retirados += 1
                self.configParser['brindes']['contador'] = str(self.contador)
                self.configParser['brindes']['numero_de_brindes_retirados'] = str(self.numero_de_brindes_retirados)
            else:
                self.configParser['brindes']['contador'] = str(self.contador)

        if salvar_credito in [True, 'sim', 'Sim', 'SIM']:
            self.configParser['creditos']['creditos_na_maquina'] = str(self.credito)
            self.configParser['creditos']['total_reais'] = str(self.reais)
            self.write()
###ATENCAO SOFTWARE PATENTEADO KARAOKEBOX, SUA COMERCIALIZACAO###
###INDEVIDA SERA COBRADO PATENTES PARA O PROPRIETARIO KARAOKEBOX EM###
###DIREITO POR LEI DE PROPRIEDADE INTELECTUAL, EVITE TRANSTORNOS.###

    def remove(self):
        if not self.credito <= 0:
            self.credito -= 1
            self.configParser['creditos']['creditos_na_maquina'] = str(self.credito)
            self.write()


    def limpar(self):
        self.credito = 0
        self.configParser['creditos']['creditos_na_maquina'] = str(self.credito)
        self.write()


class Tdd(QtCore.QThread):
    data_downloaded = QtCore.pyqtSignal(object)

    def __init__(self, *args, **kwargs):
        QtCore.QThread.__init__(self, *args, **kwargs)

    def run(self):
        self.data_downloaded.emit('vai')


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self, *args, **kwargs):
        QtWidgets.QMainWindow.__init__(self, *args, **kwargs)
        self.set_config = setConf()
        self.set_config.create()
        self.set_config.read()
        self.set_config.verify()
        self.set_config.update_variable()
        
        self.tambor = threading.Thread(target=self.song_tambor, name='tambor', daemon=True)
        self.som_credito = threading.Thread(target=self.song_credito, name='credito_song', daemon=True)
        self.som_erro = threading.Thread(target=self.song_erro, name='erro_song', daemon=True)
        self.som_brinde = threading.Thread(target=self.song_brinde, name='brinde_song', daemon=True)
        #self.wall = threading.Thread(target=self.wallpaper, name='wall')
        self.update_fila = threading.Thread(target=self.atualizar_fila, name='filazinha', daemon=False)
        
        self.setupUi(self)
        self.showFullScreen()
        self.catalogo = Catalogo(self)

        test = Tdd(self)
        test.data_downloaded.connect(self.wallpaper)
        test.start()

        self.run()
        if not modo_credito in [True, 'sim', 'Sim' 'SIM']:
            self.label_credito.setText(f'<html><head/><body><p><span style=" font-size:18pt; font-weight:600;">LIVRE</span></p></body></html>')

        self.caixa = Caixa(self)
        self.atualizar_credito()
        self.fila = Fila()
        self.update_fila.start()
        self.ordem = '' # NUMEROS DIGITADOS
        self.existe = False # SE EXISTE O ÍNDICE NO CATÁLOGO
        self.redimensionado = False
        self.reproduzindo = False
        self.song = False
        self.one = 0
        self.inferior = False
        self.quit = False
        self.volume = 100
        self.caps = False

        # OUVINDO SINAIS DO MENU DE CONFIGURAÇÕES
        self.radioButton_nota_final_sim.clicked.connect(lambda: self.update('nota_final'))
        self.radioButton_nota_final_nao.clicked.connect(lambda: self.update('nota_final'))
        self.radioButton_gratis_sim.clicked.connect(lambda: self.update('gratis_nota_maxima'))
        self.radioButton_gratis_nao.clicked.connect(lambda: self.update('gratis_nota_maxima'))
        self.radioButton_salvar_credito_sim.clicked.connect(lambda: self.update('salvar_credito'))
        self.radioButton_salvar_credito_nao.clicked.connect(lambda: self.update('salvar_credito'))

        self.radioButton_modo_credito.clicked.connect(lambda: self.update('modo_credito'))
        self.radioButton_modo_livre.clicked.connect(lambda: self.update('modo_credito'))

        self.comboBox_nota_minima.currentIndexChanged.connect(lambda: self.update('nota_minima')) #
        self.comboBox_nota_minima.installEventFilter(self)

        self.comboBox_pulso.currentIndexChanged.connect(lambda: self.update('pulso'))
        self.comboBox_pulso.installEventFilter(self)

        self.comboBox_brinde.currentIndexChanged.connect(lambda: self.update('sortear_brinde'))
        self.comboBox_brinde.installEventFilter(self)

        self.shadow = QGraphicsDropShadowEffect()
        self.shadow.setBlurRadius(3)
        self.shadow.setXOffset(6)
        self.shadow.setYOffset(6)
        self.shadow.setColor(QtGui.QColor("#1C1C1C"))
        self.nota.setGraphicsEffect(self.shadow)


    def run(self):
        """ Seta os valores no menu de configuração a partir do txt (se este for alterado) ao iniciar o sistema"""

        if nota_final in [True, 'sim', 'Sim', 'SIM']:
            self.radioButton_nota_final_sim.setChecked(True)
        else:
            self.radioButton_nota_final_nao.setChecked(True)
        
        if gratis_nota_maxima in [True, 'sim', 'Sim', 'SIM']:
            self.radioButton_gratis_sim.setChecked(True)
        else:
            self.radioButton_gratis_nao.setChecked(True)

        if modo_credito in [True, 'sim', 'Sim', 'SIM']:
            self.radioButton_modo_credito.setChecked(True)
        else:
            self.radioButton_modo_livre.setChecked(True)

        if salvar_credito in [True, 'sim', 'Sim', 'SIM']:
            self.radioButton_salvar_credito_sim.setChecked(True)
        else:
            self.radioButton_salvar_credito_nao.setChecked(True)

        if type(nota_minima) == str:
            self.comboBox_nota_minima.setCurrentIndex(int(nota_minima[0]) - 1)
        else:
            self.comboBox_nota_minima.setCurrentIndex(nota_minima - 1)

        if type(pulso) == str:
            self.comboBox_pulso.setCurrentIndex(int(pulso[0]) - 1)
        else:
            self.comboBox_pulso.setCurrentIndex(pulso - 1)

        if type(sortear_brinde) == str:
            self.comboBox_brinde.setCurrentIndex(int(sortear_brinde))
        else:
            self.comboBox_brinde.setCurrentIndex(sortear_brinde)


    def eventFilter(self, source, event):
        if event.type() == QtCore.QEvent.KeyPress: # and source is self.comboBox_nota_minima
            if event.key() == 69:
                self.stackedWidget.setCurrentIndex(0)
                return super(MainWindow, self).eventFilter(source, event)
            else:
                return super(MainWindow, self).eventFilter(source, event)
        else:
            return super(MainWindow, self).eventFilter(source, event)


    def update(self, chave):
        """ Para cada alteração no menu, atualizar sua respectiva variável e atualiza o txt """

        if chave == 'nota_minima':
            self.set_config.configParser['conf']['nota_minima'] = str(self.comboBox_nota_minima.currentIndex() + 1) + '0'
            self.set_config.write()
            globals()['nota_minima'] = str(self.comboBox_nota_minima.currentIndex() + 1) + '0'

        elif chave == 'pulso':
            self.set_config.configParser['conf']['pulso'] = str(self.comboBox_pulso.currentIndex() + 1)
            self.set_config.write()
            globals()['pulso'] = self.comboBox_pulso.currentIndex() + 1

        elif chave == 'sortear_brinde':
            self.set_config.configParser['conf']['sortear_brinde'] = str(self.comboBox_brinde.currentIndex())
            self.set_config.write()
            globals()['sortear_brinde'] = (self.comboBox_brinde.currentIndex())

        elif chave == 'nota_final':
            if self.radioButton_nota_final_sim.isChecked():
                self.set_config.configParser['conf']['nota_final'] = str('sim')
                self.set_config.write()
                globals()['nota_final'] = str('sim')
            else:
                self.set_config.configParser['conf']['nota_final'] = str('nao')
                self.set_config.write()
                globals()['nota_final'] = str('nao')

        elif chave == 'gratis_nota_maxima':
            if self.radioButton_gratis_sim.isChecked():
                self.set_config.configParser['conf']['gratis_nota_maxima'] = str('sim')
                self.set_config.write()
                globals()['gratis_nota_maxima'] = str('sim')
            else:
                self.set_config.configParser['conf']['gratis_nota_maxima'] = str('nao')
                self.set_config.write()
                globals()['gratis_nota_maxima'] = str('nao')

        elif chave == 'salvar_credito':
            if self.radioButton_salvar_credito_sim.isChecked():
                self.set_config.configParser['conf']['salvar_credito'] = str('sim')
                self.set_config.write()
                globals()['salvar_credito'] = str('sim')
            else:
                self.set_config.configParser['conf']['salvar_credito'] = str('nao')
                self.set_config.write()
                globals()['salvar_credito'] = str('nao')

        elif chave == 'modo_credito':
            if self.radioButton_modo_credito.isChecked():
                self.set_config.configParser['conf']['modo_credito'] = str('sim')
                self.set_config.write()
                globals()['modo_credito'] = str('sim')
                self.atualizar_credito()
            else:
                self.set_config.configParser['conf']['modo_credito'] = str('nao')
                self.set_config.write()
                globals()['modo_credito'] = str('nao')
                livre = f'<html><head/><body><p><span style=" font-size:18pt; font-weight:600;">LIVRE</span></p></body></html>'
                self.label_credito.setText(livre)


    def closeEvent(self, event):
        os._exit(1)


    def keyPressEvent(self, event):
        try:
            key = chr(event.key())
        except ValueError:
            key = event.key()

        if self.stackedWidget.currentIndex() == 5:
            pass
        else:
            print(key)
            if key in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0']:
                if not len(self.ordem) > 6:
                    self.empty()
                    self.ordem += key
                    self.label_search.setText(self.ordem)
                    self.info = self.catalogo.search(self.ordem)
                    self.label_info.setText(self.info[0])
                else:
                    self.ordem = ''
                    self.label_search.setText('000000')

            elif key == tecla_backspace: # Se pressionar Backspace | QtCore.Qt.Key
                if len(self.ordem) != 0 and len(self.ordem) <=7:
                    self.empty()
                    self.ordem = self.ordem[:-1]
                    self.label_search.setText(self.ordem)
                    self.info = self.catalogo.search(self.ordem)
                    self.label_info.setText(self.info[0])
                    ###ATENCAO SOFTWARE PATENTEADO KARAOKEBOX, SUA COMERCIALIZACAO###
###INDEVIDA SERA COBRADO PATENTES PARA O PROPRIETARIO KARAOKEBOX EM###
###DIREITO POR LEI DE PROPRIEDADE INTELECTUAL, EVITE TRANSTORNOS.###
    #________________________________________________________________________________
            elif key == tecla_enter: # SE PRESSIONAR ENTER
                # CASO TENHA CRÉDITO E ESTEJA NO MODO CRÉDITO 
                if self.stackedWidget.currentIndex() == 4:
                    self.stackedWidget.setCurrentIndex(0)
                else:
                    if self.existe and self.caixa.credito != 0 and modo_credito in [True, 'sim', 'Sim' 'SIM']:
                        if os.path.isfile(os.path.join(caminho_para_videos, self.ordem + '.mp4')):

                            self.caixa.remove()
                            self.atualizar_credito()

                            if not self.reproduzindo:
                                if not self.caps:
                                    on_caps()
                                self.fila.add(self.ordem)
                                self.full()
                                self.start_play(os.path.join(caminho_para_videos, str(self.fila.lista[0]) + '.mp4'))
                                self.fila.remove(self.ordem)
                                self.ordem = ''
                            else:
                                self.full()
                                self.frame.show()
                                self.fila.add(self.ordem)
                                self.ordem = ''
                        else:
                            pass
                            #print('Essa música não existe na pasta de vídeos')

                    # CASO NAO TENHA CRÉDITO E ESTEJA NO MODO CRÉDITO
                    elif self.existe and self.caixa.credito == 0 and modo_credito in [True, 'sim', 'Sim' 'SIM']:
                        self.stackedWidget.setCurrentIndex(3)
                        self.som_erro = threading.Thread(target=self.song_erro, name='erro_song', daemon=True)
                        self.som_erro.start()
                        QtTest.QTest.qWait(1500)
                        self.stackedWidget.setCurrentIndex(0)
                    
                    # CASO NÃO ESTEJA NO MODO CRÉDITO
                    elif self.existe and not modo_credito in [True, 'sim', 'Sim' 'SIM']:
                        if not self.reproduzindo:
                            if not self.caps:
                                on_caps()
                            self.fila.add(self.ordem)
                            self.full()
                            self.start_play(os.path.join(caminho_para_videos, str(self.fila.lista[0]) + '.mp4'))
                            self.fila.remove(self.ordem)
                            self.ordem = ''
                        else:
                            self.full()
                            self.frame.show()
                            self.fila.add(self.ordem)
                            self.ordem = ''

            elif key == tecla_pular:
                if self.reproduzindo:
                    if len(self.fila.lista) > 0:
                        self.mediaPlayer.stop()
                        self.quit = True
                    else:
                        self.mediaPlayer.stop()
                
            elif key == tecla_credito:
                self.som_credito = threading.Thread(target=self.song_credito, name='credito_song', daemon=True)
                self.som_credito.start()
                self.caixa.add()
                self.atualizar_credito()

            elif key == tecla_limpar:
                if self.inferior:
                    self.ordem = ''
                    self.label_search.setText('000000')
                    self.frame_inferior.hide()
                    self.redimensionado = True
                else:
                    self.ordem = ''
                    self.label_search.setText('000000')

            elif key == tecla_menu:
                if self.stackedWidget.currentIndex() == 0:
                    self.stackedWidget.setCurrentIndex(1)
                elif self.stackedWidget.currentIndex() == 1:
                    self.stackedWidget.setCurrentIndex(0)
                
            elif key == tecla_aumentar_volume:
                if not self.volume == 100:
                    self.volume = self.volume + 1
                    self.mediaPlayer.setVolume(self.volume)

            elif key == tecla_diminuir_volume:
                if not self.volume == 0:
                    self.volume = self.volume - 10
                    self.mediaPlayer.setVolume(self.volume)

            elif key == 'Z':
                self.caixa.limpar()
                self.atualizar_credito()

            elif key == tecla_fechar:
                os._exit(1)


    def atualizar_credito(self):
        if modo_credito in [True, 'sim', 'Sim' 'SIM']:
            credito = self.caixa.credito
            credito = '{:02d}'.format(credito)
            credito = f'<html><head/><body><p><span style=" font-size:18pt; font-weight:600;">Créditos:<br/>{credito}</span></p></body></html>'
            self.label_credito.setText(credito)
        else:
            livre = f'<html><head/><body><p><span style=" font-size:18pt; font-weight:600;">LIVRE</span></p></body></html>'
            self.label_credito.setText(livre)


    def on_positionChanged(self, p):
        # SE A MÚSICA ACABAR
        if self.mediaPlayer.state() == 0:            
            self.mediaPlayer.stop()

            QtTest.QTest.qWait(300)
            if nota_final in [True, 'sim', 'Sim', 'SIM']:
                self.sortear()
                QtTest.QTest.qWait(6000)
                self.stackedWidget.setCurrentIndex(0)

            # SE TIVER MÚSICA NA FILA
            if len(self.fila.lista) != 0:
                self.start_play(os.path.join(caminho_para_videos, str(self.fila.lista[0]) + '.mp4'))
                del self.fila.lista[0]
            else:
                # SE NAO EXISTIR MAIS NADA NA FILA
                self.normalizar()
                self.widget.hide()
                self.mediaPlayer.stop()
                self.reproduzindo = False
                self.quit = False
        else:
            self.reproduzindo = True


    def start_play(self, path='http://clips.vorwaerts-gmbh.de/VfE_html5.mp4'):
        try:
            self.mediaPlayer.stop()
        except:
            pass
            #print('Player iniciado')
        self.widget.show()
        #self.playlist = QtMultimedia.QMediaPlaylist(self)
        url = self.parse_item(path)
        #self.playlist.addMedia(url) # PROVAVELMENTE ESSA É A FUNÇÃO RESPONSÁVEL POR CRIAR UMA FILA 
        #self.playlist.setPlaybackMode(QtMultimedia.QMediaPlaylist.CurrentItemOnce)

        self.mediaPlayer = QtMultimedia.QMediaPlayer(self, QtMultimedia.QMediaPlayer.StreamPlayback)
        self.mediaPlayer.setVideoOutput(self.widget)
        self.mediaPlayer.setMedia(url) # arg = self.playlist
        self.mediaPlayer.setVolume(self.volume)
        # self.mediaPlayer.positionChanged.connect(self.on_positionChanged)
        self.mediaPlayer.stateChanged.connect(self.on_positionChanged) 
        #self.mediaPlayer.playlist().setCurrentIndex(0)
        self.mediaPlayer.play()


    def parse_item(self, filename):
        """ Parseaia video para a codificação que o Qt possa ler """
        
        url = QtCore.QUrl.fromLocalFile(filename)
        url = QtMultimedia.QMediaContent(url)
        return url


    def song_tambor(self):
        self.song = True
        playsound.playsound(path + 'sons/tambor.mp3')


    def sortear(self):
        um = random.randint(0, 9)
        dois = random.randint(int(str(nota_minima)[0]), 9)
        tres = random.randint(0, 9)

        if um == 9 and dois == 9 and tres == 9:
            um, dois = 0, 10
            if gratis_nota_maxima in [True, 'sim', 'Sim', 'SIM']:
                for x in range(2):
                    self.caixa.add()
                    self.atualizar_credito()
                    # ADD UM SOM

        self.stackedWidget.setCurrentIndex(2)
        if not self.song:
            self.tambor.start()
        else:
            self.tambor = threading.Thread(target=self.song_tambor, name='tambor', daemon=True)
            self.tambor.start()

        for x in range(um + 1):
            self.nota.setText(f"""<html><head/><body>\n
<p style="line-height:0.5">\n
<b style="font-size:34px">PONTUAÇÃO</b>\n
<br>\n
\n
<b id="dois" style="font-size:90px">0{str(x)}</b>\n
</p>\n
</body></html>""")
            QtTest.QTest.qWait(640)

        for x in range(dois + 1):
            self.nota.setText(f"""<html><head/><body>\n
<p style="line-height:0.5">\n
<b style="font-size:34px">PONTUAÇÃO</b>\n
<br>\n
\n
<b id="dois" style="font-size:90px">{str(x)}{um}</b>\n
</p>\n
</body></html>""")
            QtTest.QTest.qWait(640)


    def full(self):
        """ Remove todas margens; redimensionado recebe True"""

        if not self.redimensionado:
            self.frame_inferior.hide()
            self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
            self.verticalLayout_2.setSpacing(0)
            self.verticalLayout_3.setContentsMargins(0, 0, 0, 0)
            self.verticalLayout_3.setSpacing(0)
            self.redimensionado = True
    

    def empty(self):
        """ Se as margens forem removidas (ou seja, redimensionado == True), mostra a barra inferior MESMO ASSIM """
  
        if self.redimensionado:
            self.frame_inferior.show()
            self.redimensionado = False
            self.inferior = True


    def normalizar(self):
        on_caps()
        self.frame.hide()
        self.frame_inferior.show()
        self.verticalLayout_2.setContentsMargins(20, 0, 20, 20)
        self.verticalLayout_2.setSpacing(0)
        self.verticalLayout_3.setContentsMargins(20, 20, 20, 20)
        self.verticalLayout_3.setSpacing(0)
        self.redimensionado = False
        self.inferior = False
        self.label_search.setText('000000')


    def wallpaper(self):
        imagens = os.listdir(path + 'imagens')
        while True:
            for x in imagens:
                QtTest.QTest.qWait(5000)
                if not self.reproduzindo:
                	self.background.setStyleSheet("QWidget#background {" f"border-image: url(imagens/{x});" "background-repeat: no-repeat;" "}")


    def atualizar_fila(self):
        while True:
            if len(self.fila.lista) != 0:
                self.label.setText(f'<b>Próxima >>> {self.fila.lista[0]}<b>')
            else:
                self.label.setText(f'<b>Próxima >>><b>')
            sleep(1)


    def song_credito(self):
        if os.path.isfile('sons/credito.mp3'):
            playsound.playsound('sons/credito.mp3')


    def song_erro(self):
        if os.path.isfile('sons/erro.mp3'):
            playsound.playsound('sons/erro.mp3')


    def song_brinde(self):
        if os.path.isfile('sons/brinde.mp3'):
            playsound.playsound('sons/brinde.mp3')


if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    w = MainWindow()
    w.show()
    sys.exit(app.exec_())


# self.shadow = QGraphicsDropShadowEffect()
# self.shadow.setBlurRadius(1)
# self.shadow.setXOffset(10)
# self.shadow.setYOffset(10)
# self.shadow.setColor(QtGui.QColor("#1C1C1C"))
# self.nota.setGraphicsEffect(self.shadow)
