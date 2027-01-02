"""Conservative static-check indicators. A match is not evidence of mastery.

Each item: English label, Bengali label, required groups of alternative AST markers.
All groups must match in the observed topic files. Never infer execution or output.
"""
def rule(en, bn, *groups):
    return en, bn, tuple(tuple(group.split("|")) for group in groups)


SPLIT = rule("Holdout or cross-validation", "আলাদা train/test বা cross-validation", "call:train_test_split|call:cross_val_score|call:cross_validate|call:TimeSeriesSplit|call:GroupKFold")
EVAL = rule("Measure held-out performance", "holdout-এ model-এর ফল যাচাই", "call:mean_absolute_error|call:mean_squared_error|call:root_mean_squared_error|call:r2_score|call:accuracy_score|call:f1_score|call:classification_report|call:roc_auc_score|call:average_precision_score|call:cross_val_score|call:cross_validate")
FIT = rule("Fit and predict", "model fit ও prediction", "call:fit", "call:predict|call:predict_proba|call:fit_predict")
PIPE = rule("Compose a fitted preprocessing pipeline", "preprocessing ও model pipeline-এ রাখা", "call:Pipeline|call:make_pipeline|call:ColumnTransformer")
TEST = rule("Explicit assertion or test", "অন্তত একটি assertion/edge-case test", "syntax:assert|call:assert_equal|call:assert_allclose|call:assert_array_equal|call:assertRaises|call:assertTrue")
PLOT = rule("Compare or visualize observations", "ফলাফল তুলনা বা plot", "call:plot|call:scatter|call:hist|call:bar|call:boxplot|call:heatmap|call:lineplot|call:scatterplot")
def model(name, *aliases):
    return rule("Construct " + name, name + " model তৈরি", "|".join("call:" + item for item in (name, *aliases)))


ML = {
    "001": (rule("Load or create examples", "sample data তৈরি বা পড়া", "call:read_csv|call:load_iris|call:load_diabetes|call:make_classification|call:make_regression|call:DataFrame"), SPLIT, FIT),
    "002": (rule("Inspect data", "data summary ও missing value দেখা", "call:describe|call:info", "call:isna|call:isnull"), PLOT),
    "003": (rule("Missing-value handling", "missing value handling", "call:SimpleImputer|call:KNNImputer|call:fillna|call:dropna"), SPLIT, PIPE),
    "004": (rule("Categorical encoding", "categorical encoding", "call:OneHotEncoder|call:OrdinalEncoder|call:get_dummies"), SPLIT, PIPE),
    "005": (rule("Scaling", "feature scaling", "call:StandardScaler|call:MinMaxScaler|call:RobustScaler"), SPLIT, PIPE),
    "006": (rule("Feature selection", "feature selection বা importance", "call:SelectKBest|call:SelectFromModel|call:RFE|call:permutation_importance|name:feature_importances_"), SPLIT, EVAL),
    "007": (SPLIT, PIPE, EVAL),
    "008": (model("LinearRegression"), FIT, SPLIT, rule("MAE and residual analysis", "MAE ও residual plot", "call:mean_absolute_error", "name:residuals|name:residual", "call:scatter|call:plot|call:residplot")),
    "009": (rule("Implement a repeated gradient update", "নিজে repeated gradient update", "syntax:loop", "name:gradient|name:grad|name:dw|name:db|name:gradients", "name:learning_rate|name:lr|name:alpha"), rule("Compute loss", "loss হিসাব", "name:loss|name:cost|call:mean_squared_error|name:mse"), PLOT),
    "010": (model("PolynomialFeatures"), SPLIT, EVAL),
    "011": (model("Ridge"), model("Lasso"), SPLIT, EVAL),
    "012": (model("LogisticRegression"), FIT, SPLIT, EVAL),
    "013": (rule("Confusion matrix", "confusion matrix", "call:confusion_matrix"), rule("Precision/recall/F1", "precision, recall ও F1", "call:precision_score|call:classification_report", "call:recall_score|call:classification_report", "call:f1_score|call:classification_report"), rule("Ranking metric", "ROC-AUC অথবা PR-AUC", "call:roc_auc_score|call:average_precision_score")),
    "014": (model("KNeighborsClassifier", "KNeighborsRegressor"), PIPE, EVAL),
    "015": (model("MultinomialNB", "GaussianNB", "BernoulliNB", "ComplementNB"), SPLIT, EVAL),
    "016": (model("SVC", "LinearSVC", "SVR"), PIPE, EVAL),
    "017": (model("DecisionTreeClassifier", "DecisionTreeRegressor"), SPLIT, EVAL),
    "018": (model("BaggingClassifier", "BaggingRegressor"), model("VotingClassifier", "VotingRegressor"), EVAL),
    "019": (model("RandomForestClassifier", "RandomForestRegressor"), SPLIT, EVAL),
    "020": (model("AdaBoostClassifier", "AdaBoostRegressor"), SPLIT, EVAL),
    "021": (model("GradientBoostingClassifier", "GradientBoostingRegressor", "HistGradientBoostingClassifier", "HistGradientBoostingRegressor"), SPLIT, EVAL),
    "022": (model("XGBClassifier", "XGBRegressor"), SPLIT, EVAL),
    "023": (model("LGBMClassifier", "LGBMRegressor"), model("CatBoostClassifier", "CatBoostRegressor"), EVAL),
    "024": (model("StackingClassifier", "StackingRegressor"), SPLIT, EVAL),
    "025": (model("KMeans"), rule("Clustering quality", "cluster quality যাচাই", "call:silhouette_score|call:davies_bouldin_score|name:inertia_"), PLOT),
    "026": (model("AgglomerativeClustering"), rule("Linkage or dendrogram", "linkage/dendrogram", "call:linkage|call:dendrogram"), PLOT),
    "027": (model("DBSCAN"), rule("Check labels and noise", "cluster/noise label দেখা", "name:labels_|call:unique"), PLOT),
    "028": (model("PCA"), SPLIT, rule("Explained variance or evaluation", "explained variance অথবা model evaluation", "name:explained_variance_ratio_|call:cross_val_score|call:accuracy_score|call:f1_score")),
    "029": (model("IsolationForest", "LocalOutlierFactor", "OneClassSVM"), rule("Anomaly scores or predictions", "anomaly score/prediction", "call:score_samples|call:decision_function|call:predict|call:fit_predict"), PLOT),
    "030": (rule("Cross-validation", "cross-validation", "call:KFold|call:StratifiedKFold|call:GroupKFold|call:cross_val_score|call:cross_validate"), EVAL),
    "031": (model("GridSearchCV", "RandomizedSearchCV"), SPLIT, rule("Inspect search result", "best parameters বা CV results", "name:best_params_|name:cv_results_|name:best_score_")),
    "032": (rule("Imbalance handling", "class imbalance handling", "call:SMOTE|call:RandomOverSampler|call:RandomUnderSampler|call:compute_class_weight|name:class_weight"), SPLIT, rule("Imbalance-aware metric", "F1, recall বা PR-AUC", "call:f1_score|call:recall_score|call:average_precision_score|call:classification_report")),
    "033": (PIPE, SPLIT, FIT, EVAL),
    "034": (SPLIT, EVAL, rule("Investigate errors or learning curves", "error analysis বা learning curve", "name:residuals|name:errors|call:learning_curve|call:confusion_matrix|call:validation_curve")),
    "035": (rule("SHAP explainer", "SHAP explanation", "call:Explainer|call:TreeExplainer|call:KernelExplainer|call:LinearExplainer|call:shap_values"), rule("LIME explainer", "LIME explanation", "call:LimeTabularExplainer|call:LimeImageExplainer|call:LimeTextExplainer|call:explain_instance")),
    "036": (SPLIT, FIT, EVAL, TEST),
    "037": (SPLIT, FIT, EVAL, TEST),
    "038": (SPLIT, EVAL, TEST),
    "039": (model("TimeSeriesSplit"), rule("Chronological feature or index handling", "সময় অনুযায়ী data/feature সাজানো", "call:sort_index|call:sort_values|call:shift|call:rolling"), EVAL),
    "040": (rule("Calibrated probabilities", "probability calibration", "call:CalibratedClassifierCV|call:calibration_curve|call:brier_score_loss"), rule("Threshold selection", "threshold পরীক্ষা", "name:threshold|name:thresholds", "call:predict_proba|call:precision_recall_curve|call:roc_curve"), EVAL),
    "041": (rule("Compare distributions or splits", "dataset shift তুলনা", "call:ks_2samp|call:wasserstein_distance|call:population_stability_index|name:shifted|name:shifted_data|name:shift"), EVAL, PLOT),
}

# Relevant curriculum topics, not mandatory prerequisites.
RELATED_ML = {
    "001": ("002","007"), "002": ("003","006"), "003": ("004","033"), "004": ("005","033"),
    "005": ("009","014"), "006": ("007","033"), "007": ("030","033"), "008": ("009","010","011"),
    "009": ("005","011","012"), "010": ("011","034"), "011": ("034","030"), "012": ("013","040"),
    "013": ("032","040"), "014": ("005","016"), "015": ("013","032"), "016": ("005","031"),
    "017": ("019","034"), "018": ("019","024"), "019": ("020","031"), "020": ("021","022"),
    "021": ("022","023"), "022": ("023","031"), "023": ("022","031"), "024": ("030","034"),
    "025": ("026","027"), "026": ("025","027"), "027": ("025","029"), "028": ("005","006"),
    "029": ("027","041"), "030": ("007","031","039"), "031": ("030","033"),
    "032": ("013","040"), "033": ("003","004","007"), "034": ("011","041"),
    "035": ("019","034"), "036": ("008","033","034"), "037": ("012","013","040"),
    "038": ("034","036","037"), "039": ("007","030"), "040": ("013","032"), "041": ("034","039"),
}

EXTRA = {
    "foundations-013": (rule("HTTP request and JSON parsing", "HTTP request ও JSON parsing", "call:get|call:post|call:request", "call:json|call:loads"), rule("Timeout and status handling", "timeout ও status handling", "name:timeout", "call:raise_for_status|name:status_code"), TEST),
    "foundations-014": (model("FastAPI"), rule("Typed request model and routes", "Pydantic request model ও API routes", "name:BaseModel", "call:get", "call:post"), rule("Endpoint test", "API endpoint test", "call:TestClient", "syntax:assert|call:assertEqual")),
    "foundations-015": (rule("Test fixtures or parametrization", "pytest fixture অথবা parameterized test", "call:fixture|name:fixture|call:parametrize"), rule("API test client", "API test client", "call:TestClient"), TEST),
    "llm-016": (rule("Provider adapter with response parsing", "provider adapter ও result parsing", "call:create|call:invoke|call:generate", "name:output_text|name:usage|call:json|call:loads"), rule("Timeout and bounded retries", "timeout ও সীমিত retry-এর ইঙ্গিত", "name:timeout", "name:max_retries|name:max_attempts|name:attempts"), TEST),
    "modern-ai-013": (rule("Agent construction and tool registry", "agent তৈরি ও tool registry", "call:create_agent", "name:tools|name:tool"), rule("Agent invocation and bound", "agent invocation ও step limit-এর ইঙ্গিত", "call:invoke|call:ainvoke", "name:recursion_limit|name:max_steps|name:step_limit"), TEST),
    "modern-ai-014": (rule("MCP server/tool construction", "MCP server ও tool তৈরি", "call:FastMCP|call:MCPServer", "call:tool|name:tool"), rule("Tool discovery and invocation", "tool list ও invocation", "call:list_tools", "call:call_tool"), TEST),
    "applied-ai-013": (rule("Capture latency and structured traces", "latency ও structured trace", "call:perf_counter|call:monotonic", "call:dumps|call:write|call:info"), rule("Record token and request identifiers", "token ও request ID", "name:usage|name:token_count|name:input_tokens|name:output_tokens", "name:request_id|name:trace_id"), TEST),
    "foundations-003": (rule("NumPy arrays and operations", "NumPy array ও operations", "call:array|call:arange|call:zeros", "call:reshape|call:sum|call:dot"), TEST),
    "foundations-004": (rule("Pandas operations", "Pandas data manipulation", "call:read_csv|call:DataFrame", "call:groupby|call:merge|call:drop|call:fillna"), TEST),
    "foundations-005": (PLOT,),
    "deep-learning-002": (rule("Tensor and gradient", "tensor ও autograd", "call:tensor|call:randn|call:zeros", "call:backward|call:grad"), TEST),
    "deep-learning-003": (rule("Training loop", "training loop, loss ও optimizer step", "syntax:loop", "call:backward", "call:step", "call:zero_grad"), rule("Evaluation mode", "evaluation mode", "call:eval|call:no_grad|call:inference_mode")),
    "deep-learning-008": (model("Conv2d", "Conv2D"), rule("Training or inference", "training অথবা inference", "call:backward|call:fit|call:predict"), TEST),
    "computer-vision-001": (rule("Image read and manipulation", "image read ও manipulation", "call:imread|call:open", "call:resize|call:cvtColor"), TEST),
    "computer-vision-005": (rule("Detection model or predictor", "detection model বা predictor", "call:YOLO|call:fasterrcnn_resnet50_fpn|call:predict"), TEST),
    "computer-vision-014": (model("YOLO"), rule("Train or predict", "train অথবা predict", "call:train|call:predict|call:val"), TEST),
}

def rubric(topic_id):
    if topic_id.startswith("machine-learning-"):
        return ML.get(topic_id.rsplit("-", 1)[1], ())
    return EXTRA.get(topic_id, ())

MARKERS = {marker for rules in (*ML.values(), *EXTRA.values()) for _, _, groups in rules for group in groups for marker in group}
GENERIC_MARKERS = {"call:fit", "call:predict", "call:train", "call:backward", "call:DataFrame", "call:read_csv", "call:plot", "syntax:assert", "syntax:loop"}
MARKERS |= GENERIC_MARKERS

def coverage(topic_id, markers):
    return [(en, bn, all(set(group).intersection(markers) for group in groups))
            for en, bn, groups in rubric(topic_id)]
