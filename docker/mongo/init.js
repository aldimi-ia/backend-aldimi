// Inicialización MongoDB — aldimi_nlp_db (historial del chatbot)
db = db.getSiblingDB("aldimi_nlp_db");

db.createCollection("chat_logs");

db.chat_logs.createIndex({ session_id: 1, timestamp: 1 });
db.chat_logs.createIndex({ timestamp: -1 });

print("MongoDB listo: base aldimi_nlp_db, colección chat_logs");
