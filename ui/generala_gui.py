
import json, os, random, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from models.generala_game import GeneralaGame
from models.jugador import Jugador

CATEGORIAS=["1","2","3","4","5","6","Escalera","Full","Póker","Generala"]

class GeneralaGUI:
    def __init__(self,root):
        self.root=root
        self.root.title("Generala - Tkinter (Large Font)")
        self.root.geometry("950x700")
        self.jugadores=self._preguntar_jugadores()
        self.game=GeneralaGame(self.jugadores)
        self.game.reiniciar_turno()
        self._construir_ui()
        self._refresh_all()
        self.root.after(250,self._quizas_turno_cpu)
    def _construir_ui(self):
        fuente_base=("Arial",18)
        fuente_dado=("Arial",48,"bold")
        # Estado
        self.frame_estado=ttk.Frame(self.root,padding=8)
        self.frame_estado.pack(fill="x")
        self.lbl_estado=tk.Label(self.frame_estado,text="",font=("Arial",22,"bold"))
        self.lbl_estado.pack(side="left")
        self.lbl_tiradas=tk.Label(self.frame_estado,text="",font=("Arial",18))
        self.lbl_tiradas.pack(side="right")
        # Dados
        self.frame_dados=ttk.Frame(self.root,padding=8)
        self.frame_dados.pack()
        self.dado_labels=[]
        for i in range(5):
            lbl=tk.Label(self.frame_dados,text="1",font=fuente_dado,width=3,relief="ridge",bd=3)
            lbl.grid(row=0,column=i,padx=12,pady=12)
            lbl.bind("<Button-1>",lambda e,i=i:self._toggle_dado(i))
            self.dado_labels.append(lbl)
        # Botones acción
        self.frame_acciones=ttk.Frame(self.root,padding=8)
        self.frame_acciones.pack()
        self.btn_lanzar=tk.Button(self.frame_acciones,text="🎲 Lanzar",font=fuente_base,command=self._lanzar)
        self.btn_guardar=tk.Button(self.frame_acciones,text="💾 Guardar",font=fuente_base,command=self._guardar_partida)
        self.btn_cargar=tk.Button(self.frame_acciones,text="📂 Cargar",font=fuente_base,command=self._cargar_partida)
        self.btn_nuevo=tk.Button(self.frame_acciones,text="🔄 Nuevo",font=fuente_base,command=self._nuevo_juego)
        for b in [self.btn_lanzar,self.btn_guardar,self.btn_cargar,self.btn_nuevo]:
            b.pack(side="left",padx=10,pady=5)
        # Categorías
        self.frame_categorias=ttk.LabelFrame(self.root,text="Categorías",padding=8)
        self.frame_categorias.pack(fill="x",padx=8,pady=8)
        self.category_buttons={}
        for c in CATEGORIAS:
            b=tk.Button(self.frame_categorias,text=c,font=fuente_base,width=10,command=lambda c=c:self._elegir_categoria(c))
            b.pack(side="left",padx=5,pady=4)
            self.category_buttons[c]=b
        # Puntajes
        self.frame_scores=ttk.LabelFrame(self.root,text="Puntajes",padding=8)
        self.frame_scores.pack(fill="both",expand=True,padx=8,pady=8)
        cols=[f"p{i+1}" for i in range(len(self.jugadores))]
        self.scores=ttk.Treeview(self.frame_scores,columns=cols,show="headings",height=12)
        for i,j in enumerate(self.jugadores):
            cid=cols[i];self.scores.heading(cid,text=j.nombre);self.scores.column(cid,anchor="center",width=150)
        self.scores.pack(fill="both",expand=True)
        self.row_ids={}
        for cat in CATEGORIAS:
            rid=self.scores.insert("", "end", values=[""]*len(self.jugadores))
            self.row_ids[cat]=rid
        self.total_row=self.scores.insert("", "end", values=[""]*len(self.jugadores))
    def _toggle_dado(self,i):
        j=self.game.jugador_actual
        if not j.es_humano:return
        d=self.game.dados[i];d.toggle_bloqueado();self._refresh_dados();self._refresh_categorias()
    def _lanzar(self):
        try:self.root.bell()
        except:pass
        self._animar_dados(700,90)
    def _animar_dados(self,duracion,intervalo):
        pasos=max(1,duracion//intervalo)
        def frame(n):
            if n>=pasos:
                self.game.lanzar_dados();self._refresh_all();return
            for lbl in self.dado_labels: lbl.config(text=str(random.randint(1,6)))
            self.root.after(intervalo,lambda:frame(n+1))
        frame(0)
    def _elegir_categoria(self,c):
        j=self.game.jugador_actual
        if not j.es_humano:return
        p=self.game.calcular_puntaje(c)
        try:j.asignar_puntaje(c,p)
        except ValueError as e:
            messagebox.showerror("Error",str(e));return
        messagebox.showinfo("Puntaje",f"{j.nombre} anotó {p} puntos en {c}.")
        self._fin_turno_o_siguiente()
    def _fin_turno_o_siguiente(self):
        if all(len(j.puntajes)==len(CATEGORIAS) for j in self.jugadores): self._finalizar_partida();return
        self.game.siguiente_jugador();self._refresh_all();self.root.after(250,self._quizas_turno_cpu)
    def _quizas_turno_cpu(self):
        j=self.game.jugador_actual
        if j.es_humano:return
        while self.game.lanzamientos_restantes>0:
            self.game.lanzar_dados()
            if self.game.lanzamientos_restantes>0:
                holds=self.game.ia_elegir_holds()
                for i,d in enumerate(self.game.dados): d.bloqueado=(i in holds)
        cat,p=self.game.ia_mejor_categoria(j)
        if cat is None:cat=j.categorias_disponibles()[0] if j.categorias_disponibles() else None;p=0
        j.asignar_puntaje(cat,p)
        messagebox.showinfo("CPU",f"{j.nombre} anotó {p} en {cat}.")
        self._fin_turno_o_siguiente()
    def _guardar_partida(self):
        estado={"jugadores":[{"nombre":j.nombre,"es_humano":j.es_humano,"puntajes":j.puntajes,"total":j.total} for j in self.jugadores],
                "indice_actual":self.game.indice_actual,"valores_dados":[d.valor for d in self.game.dados],
                "dados_bloqueados":[d.bloqueado for d in self.game.dados],"lanzamientos_restantes":self.game.lanzamientos_restantes}
        with open("partida_generala.json","w",encoding="utf-8") as f: import json; json.dump(estado,f,ensure_ascii=False,indent=2)
        messagebox.showinfo("Guardado","Partida guardada.")
    def _cargar_partida(self):
        if not os.path.exists("partida_generala.json"): messagebox.showwarning("Cargar","No existe partida.");return
        import json
        with open("partida_generala.json","r",encoding="utf-8") as f: est=json.load(f)
        if len(est.get("jugadores",[]))!=len(self.jugadores):
            self.jugadores=[Jugador(j["nombre"],j.get("es_humano",True)) for j in est["jugadores"]]
            self.game.jugadores=self.jugadores
        for j,jd in zip(self.jugadores,est["jugadores"]):
            j.nombre,j.es_humano=jd["nombre"],jd.get("es_humano",True)
            j.puntajes={k:int(v) for k,v in jd["puntajes"].items()};j.total=int(jd["total"])
        self.game.indice_actual=int(est["indice_actual"]);self.game.lanzamientos_restantes=int(est["lanzamientos_restantes"])
        for d,v,h in zip(self.game.dados,est["valores_dados"],est["dados_bloqueados"]): d.set_valor(v);d.bloqueado=bool(h)
        self._refresh_all();messagebox.showinfo("Cargar","Partida cargada.")
    def _nuevo_juego(self):
        for j in self.jugadores:j.puntajes={};j.total=0
        self.game.indice_actual=0;self.game.reiniciar_turno();self._refresh_all()
    def _refresh_all(self):
        self._refresh_header();self._refresh_dados();self._refresh_categorias();self._refresh_scores()
    def _refresh_header(self):
        j=self.game.jugador_actual
        self.lbl_estado.config(text=f"Turno: {j.nombre} {'(Humano)' if j.es_humano else '(CPU)'}")
        self.lbl_tiradas.config(text=f"Tiradas restantes: {self.game.lanzamientos_restantes}")
        estado=tk.NORMAL if j.es_humano else tk.DISABLED
        self.btn_lanzar.config(state=estado)
        for b in self.category_buttons.values(): b.config(state=estado)
    def _refresh_dados(self):
        for lbl,d in zip(self.dado_labels,self.game.dados): lbl.config(text=f"{d.valor}{'🔒' if d.bloqueado else ''}")
    def _refresh_categorias(self):
        j=self.game.jugador_actual
        if not j.es_humano:
            for c,b in self.category_buttons.items(): b.config(text=c)
            return
        val=self.game.obtener_valores()
        for c,b in self.category_buttons.items():
            pot=GeneralaGame.puntaje_categoria(c,val)
            estado=tk.NORMAL if c in j.categorias_disponibles() else tk.DISABLED
            b.config(text=f"{c} ({pot})",state=estado)
    def _refresh_scores(self):
        for cat,rid in self.row_ids.items():
            vals=[j.puntajes.get(cat,"") for j in self.jugadores];self.scores.item(rid,values=vals)
        totals=[f"TOTAL: {j.total}" for j in self.jugadores];self.scores.item(self.total_row,values=totals)
    def _finalizar_partida(self):
        res=sorted(((j.nombre,j.total) for j in self.jugadores),key=lambda x:x[1],reverse=True)
        msg="Resultado final:\n\n"+"\n".join([f"{n}: {t}" for n,t in res])+f"\n\nGanador: {res[0][0]}"
        messagebox.showinfo("Fin del juego",msg)
    def _preguntar_jugadores(self):
        n=simpledialog.askstring("Jugadores","Tu nombre:",initialvalue="Jugador") or "Jugador"
        c=simpledialog.askinteger("Jugadores","Cantidad de jugadores (1-4):",minvalue=1,maxvalue=4,initialvalue=2) or 2
        j=[Jugador(n,True)]
        for i in range(1,c): j.append(Jugador(f"CPU {i}",False))
        return j
