import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, roc_auc_score, roc_curve,
                             confusion_matrix, classification_report)
import warnings

warnings.filterwarnings('ignore')

# ============================================
# 1. СОЗДАНИЕ СМОДЕЛИРОВАННОГО НАБОРА ДАННЫХ
# ============================================
np.random.seed(42)
n_samples = 5000

data = {
    'age': np.random.normal(40, 12, n_samples).astype(int),
    'income': np.random.lognormal(10.5, 0.6, n_samples).astype(int),
    'loan_amount': np.random.lognormal(11, 0.8, n_samples).astype(int),
    'loan_term': np.random.choice([12, 24, 36, 48, 60], n_samples, p=[0.1, 0.2, 0.35, 0.25, 0.1]),
    'credit_history_length': np.random.normal(15, 8, n_samples).astype(int),
    'num_previous_loans': np.random.poisson(3, n_samples),
    'marital_status': np.random.choice(['Single', 'Married', 'Divorced', 'Widowed'], n_samples,
                                       p=[0.3, 0.5, 0.15, 0.05]),
    'education': np.random.choice(['High School', 'Bachelor', 'Master', 'PhD'], n_samples,
                                  p=[0.3, 0.4, 0.25, 0.05]),
    'employment_status': np.random.choice(['Employed', 'Self-Employed', 'Unemployed', 'Retired'], n_samples,
                                          p=[0.6, 0.2, 0.1, 0.1]),
    'has_co_signer': np.random.choice([0, 1], n_samples, p=[0.7, 0.3]),
    'debt_to_income_ratio': np.random.beta(2, 5, n_samples) * 100,
    'num_dependents': np.random.poisson(1, n_samples)
}

df = pd.DataFrame(data)

# Добавим целевую переменную — просрочка (default)
# Вероятность зависит от нескольких факторов
default_prob = (
        -1.5 +
        0.03 * (df['debt_to_income_ratio'] - 30) +
        0.5 * (df['employment_status'] == 'Unemployed').astype(int) +
        0.3 * (df['employment_status'] == 'Self-Employed').astype(int) -
        0.02 * (df['income'] / df['loan_amount'] * 100) +
        0.02 * (df['loan_term'] - 30) -
        0.5 * df['has_co_signer'] +
        0.01 * np.random.normal(0, 1, n_samples)
)

df['default'] = (1 / (1 + np.exp(-default_prob)) > np.random.uniform(0, 1, n_samples)).astype(int)

print(f"Размер датасета: {df.shape}")
print(f"Доля просрочек: {df['default'].mean():.2%}")

# ============================================
# 2. ПРЕДВАРИТЕЛЬНЫЙ АНАЛИЗ И ОЧИСТКА ДАННЫХ
# ============================================
print("\n" + "=" * 60)
print("ПРОВЕРКА ПРОПУСКОВ И ДУБЛИКАТОВ")
print("=" * 60)

print(f"Пропуски в данных:\n{df.isnull().sum()}")
print(f"\nКоличество дубликатов: {df.duplicated().sum()}")

# Удалим дубликаты, если есть
df = df.drop_duplicates()

# Проверка выбросов
print("\n" + "=" * 60)
print("СТАТИСТИКА ДАННЫХ")
print("=" * 60)
print(df.describe())

# ============================================
# 3. КОДИРОВАНИЕ КАТЕГОРИАЛЬНЫХ ПРИЗНАКОВ
# ============================================
print("\n" + "=" * 60)
print("КОДИРОВАНИЕ ПРИЗНАКОВ")
print("=" * 60)

# Label Encoding для бинарных и ordinal признаков
le_dict = {}

# One-Hot Encoding для номинальных признаков
df_encoded = pd.get_dummies(df, columns=['marital_status', 'education', 'employment_status'],
                            drop_first=True, dtype=int)

# Разделение на признаки и целевую переменную
X = df_encoded.drop('default', axis=1)
y = df_encoded['default']

print(f"Признаков после кодирования: {X.shape[1]}")
print(f"Признаки: {list(X.columns)}")

# ============================================
# 4. РАЗДЕЛЕНИЕ И МАСШТАБИРОВАНИЕ
# ============================================
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2,
                                                    random_state=42, stratify=y)

# Стандартизация числовых признаков
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

print(f"\nОбучающая выборка: {X_train.shape[0]} объектов")
print(f"Тестовая выборка: {X_test.shape[0]} объектов")

# ============================================
# 5. ОБУЧЕНИЕ МОДЕЛЕЙ
# ============================================

# 5.1 Логистическая регрессия
print("\n" + "=" * 60)
print("ЛОГИСТИЧЕСКАЯ РЕГРЕССИЯ")
print("=" * 60)

lr_model = LogisticRegression(max_iter=1000, random_state=42)
lr_model.fit(X_train_scaled, y_train)

y_pred_lr = lr_model.predict(X_test_scaled)
y_pred_proba_lr = lr_model.predict_proba(X_test_scaled)[:, 1]

# 5.2 Случайный лес
print("\n" + "=" * 60)
print("СЛУЧАЙНЫЙ ЛЕС")
print("=" * 60)

rf_model = RandomForestClassifier(n_estimators=100, max_depth=10,
                                  min_samples_split=20, random_state=42)
rf_model.fit(X_train_scaled, y_train)

y_pred_rf = rf_model.predict(X_test_scaled)
y_pred_proba_rf = rf_model.predict_proba(X_test_scaled)[:, 1]

# ============================================
# 6. НЕЙРОННАЯ СЕТЬ (ОПЦИОНАЛЬНО)
# ============================================
print("\n" + "=" * 60)
print("НЕЙРОННАЯ СЕТЬ")
print("=" * 60)

try:
    import tensorflow as tf
    from tensorflow import keras

    nn_model = keras.Sequential([
        keras.layers.Dense(64, activation='relu', input_shape=(X_train_scaled.shape[1],)),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(32, activation='relu'),
        keras.layers.Dropout(0.2),
        keras.layers.Dense(16, activation='relu'),
        keras.layers.Dense(1, activation='sigmoid')
    ])

    nn_model.compile(optimizer='adam',
                     loss='binary_crossentropy',
                     metrics=['accuracy'])

    history = nn_model.fit(X_train_scaled, y_train,
                           epochs=20, batch_size=32,
                           validation_split=0.2, verbose=0)

    y_pred_proba_nn = nn_model.predict(X_test_scaled, verbose=0).flatten()
    y_pred_nn = (y_pred_proba_nn > 0.5).astype(int)

    nn_available = True
    print("Нейронная сеть обучена успешно")
except ImportError:
    print("TensorFlow не установлен, нейронная сеть пропущена")
    nn_available = False

# ============================================
# 7. ОЦЕНКА МОДЕЛЕЙ
# ============================================
print("\n" + "=" * 60)
print("СРАВНЕНИЕ МОДЕЛЕЙ")
print("=" * 60)


def evaluate_model(y_true, y_pred, y_proba, model_name):
    """Функция для оценки модели"""
    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred)
    roc_auc = roc_auc_score(y_true, y_proba)

    return {
        'Model': model_name,
        'Accuracy': accuracy,
        'Precision': precision,
        'Recall': recall,
        'F1-Score': f1,
        'ROC-AUC': roc_auc
    }


# Собираем результаты
results = []
results.append(evaluate_model(y_test, y_pred_lr, y_pred_proba_lr, 'Logistic Regression'))
results.append(evaluate_model(y_test, y_pred_rf, y_pred_proba_rf, 'Random Forest'))

if nn_available:
    results.append(evaluate_model(y_test, y_pred_nn, y_pred_proba_nn, 'Neural Network'))

# Создаем DataFrame с результатами
results_df = pd.DataFrame(results)
results_df = results_df.set_index('Model')
print(results_df.round(4))

# ============================================
# 8. ВИЗУАЛИЗАЦИЯ РЕЗУЛЬТАТОВ
# ============================================

# 8.1 ROC-кривые
plt.figure(figsize=(10, 6))

fpr_lr, tpr_lr, _ = roc_curve(y_test, y_pred_proba_lr)
fpr_rf, tpr_rf, _ = roc_curve(y_test, y_pred_proba_rf)

plt.plot(fpr_lr, tpr_lr, label=f'Logistic Regression (AUC = {roc_auc_score(y_test, y_pred_proba_lr):.3f})')
plt.plot(fpr_rf, tpr_rf, label=f'Random Forest (AUC = {roc_auc_score(y_test, y_pred_proba_rf):.3f})')

if nn_available:
    fpr_nn, tpr_nn, _ = roc_curve(y_test, y_pred_proba_nn)
    plt.plot(fpr_nn, tpr_nn, label=f'Neural Network (AUC = {roc_auc_score(y_test, y_pred_proba_nn):.3f})')

plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier')
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('ROC-кривые для моделей')
plt.legend()
plt.grid(True, alpha=0.3)
plt.show()

# 8.2 Важность признаков (Random Forest)
feature_importance = pd.DataFrame({
    'feature': X.columns,
    'importance': rf_model.feature_importances_
}).sort_values('importance', ascending=False)

plt.figure(figsize=(10, 6))
plt.barh(feature_importance['feature'][:15][::-1],
         feature_importance['importance'][:15][::-1])
plt.xlabel('Важность')
plt.title('Топ-15 важных признаков (Random Forest)')
plt.tight_layout()
plt.show()

# 8.3 Confusion Matrix для лучшей модели
best_model_name = results_df['ROC-AUC'].idxmax()
print(f"\nЛучшая модель по ROC-AUC: {best_model_name}")

if best_model_name == 'Logistic Regression':
    best_y_pred = y_pred_lr
elif best_model_name == 'Random Forest':
    best_y_pred = y_pred_rf
else:
    best_y_pred = y_pred_nn

cm = confusion_matrix(y_test, best_y_pred)
plt.figure(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['No Default', 'Default'],
            yticklabels=['No Default', 'Default'])
plt.xlabel('Предсказано')
plt.ylabel('Фактически')
plt.title(f'Confusion Matrix - {best_model_name}')
plt.tight_layout()
plt.show()

# ============================================
# 9. ВЫВОДЫ
# ============================================
print("\n" + "=" * 60)
print("ВЫВОДЫ И РЕКОМЕНДАЦИИ")
print("=" * 60)
print("""
1. Логистическая регрессия показывает хорошие результаты и легко интерпретируется.
   Подходит для случаев, когда важна объяснимость решений (регуляторные требования).

2. Случайный лес обычно даёт лучшую точность за счёт способности улавливать
   нелинейные зависимости. Также предоставляет оценку важности признаков.

3. Нейронная сеть может показать лучшие результаты при большом количестве данных
   и сложных взаимосвязях, но менее интерпретируема.

Рекомендация: Использовать Random Forest как основную модель из-за баланса
между точностью и интерпретируемостью. Логистическая регрессия может 
использоваться как baseline и для регуляторной отчётности.
""")