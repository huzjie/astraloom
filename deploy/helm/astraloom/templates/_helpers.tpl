{{- define "astraloom.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "astraloom.fullname" -}}
{{- printf "%s-%s" .Release.Name (include "astraloom.name" .) | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "astraloom.labels" -}}
app.kubernetes.io/name: {{ include "astraloom.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}
