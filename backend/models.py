from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from .database import Base

class PatientRecord(Base):
    __tablename__ = 'patient_records'
    id = Column(Integer, primary_key=True)
    symptoms = Column(Text, nullable=False)
    structured_data = Column(Text, nullable=True)
    predicted_conditions = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False)
    risk_level = Column(String(32), nullable=False)
    recommendations = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class HealthMetric(Base):
    __tablename__ = 'health_metrics'
    id = Column(Integer, primary_key=True)
    patient_id = Column(String(64), nullable=True)
    heart_rate = Column(Float, nullable=False)
    systolic_bp = Column(Float, nullable=False)
    diastolic_bp = Column(Float, nullable=False)
    sugar_level = Column(Float, nullable=True)
    bmi = Column(Float, nullable=True)
    water_intake = Column(Float, nullable=True)
    sleep_hours = Column(Float, nullable=True)
    activity_minutes = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class ChatMessage(Base):
    __tablename__ = 'chat_messages'
    id = Column(Integer, primary_key=True)
    user_message = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    intent = Column(String(64), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Recommendation(Base):
    __tablename__ = 'recommendations'
    id = Column(Integer, primary_key=True)
    patient_id = Column(String(64), nullable=True)
    category = Column(String(64), nullable=False)
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class RiskAssessment(Base):
    __tablename__ = 'risk_assessments'
    id = Column(Integer, primary_key=True)
    patient_id = Column(String(64), nullable=True)
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String(32), nullable=False)
    summary = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)
