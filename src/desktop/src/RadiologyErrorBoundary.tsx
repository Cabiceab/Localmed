import { Component, type ErrorInfo, type ReactNode } from "react";

type Props = { children: ReactNode; onReset?: () => void };
type State = { error: string };

export default class RadiologyErrorBoundary extends Component<Props, State> {
  state: State = { error: "" };

  static getDerivedStateFromError(error: unknown): State {
    const detail = error instanceof Error ? error.message : String(error || "");
    return {
      error: detail
        ? `No se pudo mostrar la vista previa de radiología. ${detail}`
        : "No se pudo mostrar la vista previa de radiología. El archivo puede estar dañado o no ser compatible.",
    };
  }

  componentDidCatch(error: unknown, info: ErrorInfo) {
    console.error("Radiology preview error", error, info.componentStack);
  }

  render() {
    if (this.state.error) {
      return (
        <div className="card">
          <p className="error">{this.state.error}</p>
          <p className="muted">Puede cargar otro PNG, JPG o DICOM, o volver a la lista de trabajo. La aplicación sigue disponible.</p>
          <p>
            <button
              type="button"
              className="secondary"
              onClick={() => {
                this.setState({ error: "" });
                this.props.onReset?.();
              }}
            >
              Reintentar vista previa
            </button>
          </p>
        </div>
      );
    }
    return this.props.children;
  }
}
