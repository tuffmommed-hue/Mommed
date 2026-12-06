import { Button, Card, Notice } from "@/components/ui";
import { env } from "@/lib/env";
import { connectDriveAction, disconnectDriveAction, syncDriveAction } from "../actions";
import { DriveFolderForm } from "./drive-folder-form";

type Props = {
  client: { id: string; driveFolderId: string | null; driveFolderName: string | null; driveSyncedAt: Date | null; driveError: string | null };
  connected: boolean;
};

export function DriveCard({ client, connected }: Props) {
  return (
    <Card>
      <h2 className="mb-3 font-display text-3xl leading-none">Google Drive</h2>
      {!env.has.google ? (
        <p className="text-mute">Drive sync needs Google sign-in to be configured on this server.</p>
      ) : !connected ? (
        <div className="grid gap-3">
          <p className="text-mute">
            Keep this client&apos;s answers current: point to one Drive folder and its docs are indexed here. Access is
            read-only.
          </p>
          <form action={connectDriveAction}>
            <input type="hidden" name="clientId" value={client.id} />
            <Button type="submit" variant="ghost">
              Connect Google Drive
            </Button>
          </form>
        </div>
      ) : client.driveFolderId ? (
        <div className="grid gap-3">
          <p>
            <span className="font-medium">{client.driveFolderName ?? "Drive folder"}</span>
            <span className="num block text-xs text-mute">
              {client.driveSyncedAt ? `last synced ${client.driveSyncedAt.toISOString().slice(0, 16).replace("T", " ")} UTC` : "not synced yet"}
            </span>
          </p>
          {client.driveError ? <Notice tone="error">{client.driveError}</Notice> : null}
          <div className="flex flex-wrap gap-2">
            <form action={syncDriveAction}>
              <input type="hidden" name="clientId" value={client.id} />
              <Button type="submit" variant="ghost" className="min-h-9 px-3 text-sm">
                Sync now
              </Button>
            </form>
            <form action={disconnectDriveAction}>
              <input type="hidden" name="clientId" value={client.id} />
              <Button type="submit" variant="ghost" className="min-h-9 px-3 text-sm">
                Disconnect
              </Button>
            </form>
          </div>
          <p className="text-[13px] text-mute">Disconnecting removes the Drive documents from this client&apos;s sources.</p>
        </div>
      ) : (
        <DriveFolderForm clientId={client.id} />
      )}
    </Card>
  );
}
