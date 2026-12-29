import Icon, { type IconName } from "../../../../components/ui/Icon"
import { useSummaryKpis } from "../../hooks/useSummaryKpis";

const WorkflowKPIs = () => {
    const { data, isLoading, isError, refetch } = useSummaryKpis();

    if (isError || data?.success === false) {
        return (
            <div className="panel" role="alert">
                <p>No se pudieron cargar los indicadores.</p>
                <button type="button" onClick={() => refetch()}>Reintentar</button>
            </div>
        );
    }

    const summary = data?.success ? data.data : null;

    const kpis: [number | undefined, string, IconName][] = [
        [summary?.total_workflows,"Total de workflows","flow"],
        [summary?.active_workflows,"Activos","check"],
        [summary?.inactive_workflows,"Inactivo","pause"],
        [summary?.pending_versions,"Borradores pendientes","layers"]
    ]


    return (
        <div className="workflow-kpis">
            {kpis.map(([value, label, icon]) => (
                <div key={label}>
                    <span>
                        <Icon name={icon as IconName} />
                    </span>
                    <div>
                        <strong>{isLoading ? "—" : value ?? 0}</strong>
                        <small>{label}</small>
                    </div>
                </div>
            ))}
        </div>
    )
}

export default WorkflowKPIs