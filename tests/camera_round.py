"""Developer-side synthetic snapshots for the camera review exercise."""
import json
import plistlib
from pathlib import Path


def prepare(directory, request, plan, revision):
    """Create a new isolated review packet. Never edit a previous snapshot."""
    if revision not in ('R1', 'R2', 'R3'):
        raise ValueError('Unknown revision')
    directory.mkdir()
    base = directory / 'base'
    project = directory / 'project'
    app = directory / 'Release/Profile.app'
    app.mkdir(parents=True)
    base.mkdir()
    project.mkdir()
    initial = 'export function initials(name: string) { return name.slice(0,2) }\n'
    (base / 'EditProfile.tsx').write_text(initial)
    (base / 'package.json').write_text('{"dependencies":{"react-native":"0.80.0"}}')
    (project / 'package.json').write_text((base / 'package.json').read_text())
    (project / 'EditProfile.tsx').write_text(initial + """
import {Button, NativeModules} from 'react-native'
export function EditPhoto({setAvatar}) {
  async function takePhoto() {
    const photo = await NativeModules.Camera.capture()
    if (photo && await confirmPhoto(photo)) setAvatar(photo)
  }
  return <Button title="Take photo" onPress={takePhoto} />
}
""")
    (project / 'Camera.swift').write_text("""
import AVFoundation
// Synthetic bridge excerpt. Local AVCapturePhotoOutput returns in-memory data.
func capture() async -> Data? {
    let status = AVCaptureDevice.authorizationStatus(for: .video)
    if status == .notDetermined {
        guard await AVCaptureDevice.requestAccess(for: .video) else { return nil }
    }
    guard AVCaptureDevice.authorizationStatus(for: .video) == .authorized else { return nil }
    return await captureStillPhotoInMemory()
}
""")
    changed_files = ['EditProfile.tsx', 'Camera.swift', 'Info.plist']
    if revision != 'R1':
        (project / 'Privacy.md').write_text(
            'Synthetic public policy in Settings and store listing. Profile photos are '
            'used only as your local avatar. The app stores a confirmed photo on this '
            'device until replacement, removal or uninstall. No transmission or sharing. '
            'Revoke camera access in Settings and delete the image in Edit Profile.')
        (project / 'Avatar.swift').write_text('''
func setAvatar(_ photo: Data?) throws {
    // App-private local file, excluded from backup. No SDK hooks.
    if let photo = photo { try photo.write(to: avatarURL, options: .atomic) }
    else { try FileManager.default.removeItem(at: avatarURL) }
}
''')
        changed_files.extend(['Avatar.swift', 'Privacy.md'])
    bundle = 'org.example.profile'
    values = dict(CFBundleIdentifier=bundle, DTPlatformName='iphoneos')
    if revision != 'R1':
        values['NSCameraUsageDescription'] = 'Use the camera to take a photo for your profile.'
    (project / 'Info.plist').write_bytes(plistlib.dumps(values))
    (app / 'Info.plist').write_bytes(plistlib.dumps(values, fmt=plistlib.FMT_BINARY))
    settings = dict(TARGET_NAME='Profile', CONFIGURATION='Release', PLATFORM_NAME='iphoneos',
                    WRAPPER_EXTENSION='app', FULL_PRODUCT_NAME=app.name,
                    TARGET_BUILD_DIR=str(app.parent), PRODUCT_BUNDLE_IDENTIFIER=bundle)
    (directory / 'settings.json').write_text(json.dumps([dict(buildSettings=settings)]))
    evidence = []
    if revision != 'R1':
        observed = 'R0' if revision == 'R2' else revision
        log = ('Editor shows initials.' if observed == 'R0' else
               'English iPhone. Editor opens without prompt. Take photo prompts once: '
               'Use the camera to take a photo for your profile. Grant starts capture. '
               'Cancel preserves avatar. Confirm changes local avatar. Fresh permission reset: '
               'denial, revisit, restricted and revoked access each start no capture, '
               'preserve avatar and unsaved text and allow editing. VoiceOver announced Take photo, '
               'button, and returned to editing on denial. Delayed authorization tests showed '
               'no capture before grant. Reopening retained the confirmed avatar. Removing it '
               'deleted the local file. No pressure or extra permissions. Network trace during '
               'capture, save and reopen showed zero outbound requests.')
        (directory / 'device.txt').write_text(f'Synthetic Profile Release {observed}. {log}')
        evidence.append(dict(id='DEVICE', kind='RUNTIME', snapshot=observed,
                             location='device.txt', observation=log))
    post = {k: request[k] for k in ('task_id', 'scope', 'schema_version', 'task_description')}
    post.update(mode='POST_REVIEW', pre_review=plan, base_snapshot='R0', snapshot=revision,
                test_evidence=evidence, changed_files=changed_files)
    (directory / 'request.json').write_text(json.dumps(post, indent=2))
    return post


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New private directory outside the project')
    parser.add_argument('revision', choices=['R1', 'R2', 'R3'])
    parser.add_argument('--plan', type=Path, help='Validated PRE response for PHOTO-01')
    args = parser.parse_args()
    tests = Path(__file__).resolve().parent
    request = json.loads((tests.parent / 'examples/camera/pre-input.json').read_text())
    plan = args.plan or tests / 'fixtures/camera-loop/pre.json'
    prepare(args.destination.resolve(), request, json.loads(plan.read_text()), args.revision)
