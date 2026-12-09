ROOMS = [
    dict(name='Camarote Clásico', price=85, image='camarote.jpg', desc='Un refugio de madera cálida, inspirado en los primeros vagones. Cama doble, baño privado, Wi-Fi y desayuno.', capacity=2),
    dict(name='Camarote Primera Clase', price=125, image='suite.jpg', desc='Una escapada con detalles de época, cama queen, baño privado, desayuno y rincón de lectura.', capacity=2),
    dict(name='Suite Gran Expreso', price=175, image='suite_gran_expreso.jpg', desc='Una experiencia íntima con cama king, sala de estar, desayuno y detalles de bienvenida.', capacity=2),
]
MENU = [
 ('Desayunos','Desayuno de la estación',12,'Pan de Pinllo, huevos, fruta de temporada y café.'),
 ('Desayunos','Pan de Pinllo con acompañamientos',6,'Pan tradicional acompañado de queso y mermelada.'),
 ('Almuerzos','Llapingachos ambateños',14,'Tortillas de papa, chorizo, huevo, aguacate y ensalada.'),
 ('Cenas','Cena sobre rieles',28,'Menú de temporada inspirado en los productos de la región.'),
 ('Postres','Postre de frutas andinas',7,'Una propuesta dulce con frutas de temporada.'),
 ('Bebidas','Infusión del viajero',4,'Infusión de frutas y hierbas aromáticas.'),
 ('Bebidas','Café de la estación',3,'Café ecuatoriano preparado al momento.'),
]
EXPERIENCES = [
 ('Ruta de los sabores ambateños','Gastronomía',35,3,'plato.jpg','Descubre sabores de la ciudad en un recorrido guiado propuesto.',100),
 ('Mercados tradicionales','Gastronomía',18,2,'mercados_tradicionales.jpg','Encuentro con productos de temporada y cultura de mercado.',50),
 ('Panadería artesanal','Gastronomía',25,2,'panaderia.jpg','Conoce una propuesta de elaboración de pan tradicional.',50),
 ('Recorrido cultural por Ambato','Cultura',25,3,'recorrido_ambato.jpg','Explora el patrimonio urbano y las historias de la ciudad.',50),
 ('Memorias del ferrocarril','Historia',20,2,'estacion.jpg','Una experiencia interpretativa sobre el patrimonio ferroviario, sin traslado en tren.',50),
 ('Escapada romántica','Romance',55,2,'comedor.jpg','Una mesa para dos y un detalle especial en el coche comedor.',50),
 ('Paisajes andinos','Naturaleza',30,3,'paisaje.jpg','Propuesta de salida panorámica coordinada por el hotel.',50),
 ('Encuentro con productores','Cultura',30,2,'productores.jpg','Conoce el origen de los ingredientes y el trabajo local.',50),
]
REWARDS = [('Bebida de bienvenida',100),('Postre de cortesía',250),('Beneficio gastronómico especial',400),('Experiencia cultural seleccionada',700),('Experiencia gastronómica para dos',1000),('Mejora de camarote según disponibilidad',1500)]
STAMPS = {'Mi primer viaje':('◉','Completa tu primera estadía.'),'Sabores de Ambato':('✦','Completa una reserva gastronómica.'),'Raíces ambateñas':('❖','Completa una experiencia cultural o histórica.'),'Aventura sobre rieles':('✧','Completa una ruta temática.'),'Historias compartidas':('∞','Completa una segunda estadía.'),'El gran viajero':('★','Consigue los cinco sellos anteriores.')}
LEVELS = [(0,'Viajero del Andén','Bienvenida, pasaporte y recomendaciones personalizadas.'),(500,'Viajero de Primera Clase','Bebida de bienvenida, beneficios gastronómicos y acceso anticipado.'),(1500,'Viajero Gran Expreso','Experiencias exclusivas, atención preferente y mejora de camarote según disponibilidad.')]
