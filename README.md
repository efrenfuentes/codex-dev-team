# Codex Dev Team

Equipo local de desarrollo para Codex. El planificador y el revisor usan GPT-6.3 Astra con esfuerzo alto en sesiones independientes. El desarrollador usa GPT-6.2 Sol y el ejecutor GPT-6 Luna, ambos con esfuerzo medio.

## Instalación

Requiere Git con worktrees, Python 3.9 o superior, macOS o Linux y Codex CLI autenticado. Para consultar incidencias de GitHub hace falta el conector o GitHub CLI autenticado.

```sh
./install.sh --dry-run
./install.sh
# Para restaurar la instalación anterior
./install.sh --uninstall
```

El instalador conecta los tres agentes, las siete skills, AGENTS.md y team/ a ~/.codex mediante enlaces simbólicos. Conserva los archivos anteriores en backups/ y registra las rutas en .codex-dev-team-links.json. No reemplaza un AGENTS.md diferente. Para probarlo en un directorio temporal usa CODEX_HOME. Las instrucciones de las skills presuponen la instalación habitual en ~/.codex. Mantén el repositorio en su ubicación mientras esté instalado. Cualquier edición local de los archivos enlazados cambia el comportamiento del equipo. Abre una sesión nueva de Codex para cargar las skills.

## Uso en el repositorio de una aplicación

| Comando | Resultado |
|---|---|
| `$team-doctor` | Comprueba base, herramientas, autenticación y validaciones disponibles. |
| `$team-plan Exportar el informe --base origin/main` | Crea un worktree, prepara el plan y solicita revisión. |
| `$team-fix 123` | Prepara una corrección con prueba de regresión para la incidencia. También acepta una descripción. |
| `$team-dev 001` | Implementa un plan aprobado en su worktree y ejecuta controles y revisión. |
| `$team-status` | Muestra todas las funcionalidades locales. Acepta un número para ver una sola. |
| `$team-sync 001` | Actualiza la rama si puede avanzar sin divergencias ni cambios locales. |
| `$team-clean 001` | Retira el worktree limpio y conserva rama, historial e informes. |

La activación de cada skill es explícita. No hay commits, publicación ni despliegues automáticos. El equipo no crea bases de datos ni copia secretos. Ejecuta las suites en serie si comparten servicios.

## Ciclo de vida

Los informes quedan en `.codex-team/001-nombre/` del checkout principal. El código se aísla en `.codex-team/worktrees/001-nombre/`, rama `feat/001-nombre` o `fix/001-nombre`. Git excluye esos directorios localmente. Elige la referencia de base con --base. Por defecto se busca origin/HEAD, luego develop, main o master en origin, después las ramas locales y finalmente HEAD. Actualiza las referencias remotas antes de planificar si necesitas el último cambio.

El script `.codex-team/gates.sh` del checkout principal se ejecuta con el worktree como directorio actual y BASE_SHA en el entorno. Debe ejecutar las pruebas y el análisis exigidos por el proyecto y devolver un código distinto de cero ante fallos. No ejecutes scripts de proyectos que no sean de confianza.

El helper acepta las órdenes status, doctor, init, fix, start, gates, review, final, sync y clean. Los comandos directos sync y clean solo muestran una vista previa salvo que se indique --apply. Sync usa las referencias locales, admite únicamente avance rápido y exige revisar el plan de nuevo tras cambiar de base. Si ya hay revisiones de código se requiere reconciliación manual. Clean rechaza incluso archivos ignorados. Los trabajos heredados se mantienen en su checkout original y quedan excluidos de sync y clean.

```sh
python3 ~/.codex/team/team.py status
python3 ~/.codex/team/team.py doctor
python3 -B -m unittest discover -s team/tests -v
```

Consulta [el funcionamiento de las revisiones](team/USAGE.md) para ver los límites y los controles de integridad.
