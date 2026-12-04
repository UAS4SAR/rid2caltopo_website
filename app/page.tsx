import type { Metadata } from "next";
import Link from "next/link";
import {
  CalTopoLink,
  CalTopoText,
} from "./components/CalTopoTeamsLink";
import { ReceiverOptions } from "./components/ReceiverOptions";
import { EmailContact } from "./components/EmailContact";
import { homeTitle, pageMetadata } from "./seo";
import { tutorialTranscripts } from "./tutorialTranscripts";
import { HeroShot } from "./components/HeroShot";
import { AppleIcon, GooglePlayIcon } from "./components/StoreIcons";

const contactEmail = "info@uas4sar.com";
const playStoreUrl =
  "https://play.google.com/store/apps/details?id=org.ncssar.rid2caltopo";
const appStoreUrl = "https://apps.apple.com/us/app/rid2caltopo/id6792518823";

export const metadata: Metadata = pageMetadata({
  title: homeTitle,
  absoluteTitle: true,
  description:
    "Free and managed tools that turn Remote ID observations into useful field awareness for search-and-rescue teams.",
  path: "/",
});

const freeCapabilities = [
  "Receive and display ASTM F3411 Remote ID broadcasts",
  "Record drone tracks locally on the phone or tablet",
  "Publish tracks to CalTopo maps in real time",
  "Review controller video in real time as a squinter, and coordinate clues with IC",
  "Capture potential clues and use on-device anomaly assist",
];

const managedCapabilities = [
  {
    number: "01",
    title: "FAA, airspace & land-use checks",
    copy: "Bring nearby flight restrictions, operational airspace context, and protected-land checks into the incident workflow with visible freshness and availability status.",
  },
  {
    number: "02",
    title: "Multiple R2C zones per incident",
    copy: "Coordinate multiple RID2Caltopo tablets and DroneScout Bridges, assign drone ownership, relay sightings, and suppress duplicate CalTopo tracks.",
  },
  {
    number: "03",
    title: "Flight record support",
    copy: "Retain an organization-wide record of flights that document pilot, drone, distance, time, and weather information to record incident and training flights and support FAA waiver compliance.",
  },
  {
    number: "04",
    title: "Pilot-authorized video for Incident Command",
    copy: "Let authorized IC personnel request a live drone feed. Video leaves the field tablet only after the pilot approves the connection.",
  },
];

const tutorials = [
  {
    duration: "Getting started",
    title: "Connect your CalTopo account",
    copy: "Sign in with your personal CalTopo account to work with maps you can access. Teams credentials remain an option for organizations.",
    videoSrc: "/connect-personal-caltopo-account.mp4?rev=20261130a-nomap",
    captionsSrc: "/connect-personal-caltopo-account.vtt",
    posterSrc: "/connect-personal-caltopo-account-poster.jpg",
  },
  {
    duration: "6 min • Field setup",
    title: "Set up the DroneScout Bridge",
    copy: "Choose a DS100 or DS110 bridge (DJI Enterprise drones on Pilot 2 don’t need one), enable Relay ping, place it for useful line of sight, and verify reception before operations.",
    videoSrc: "/dronescout-bridge-setup.mp4?rev=20261129c-feedback",
    captionsSrc: "/dronescout-bridge-setup.vtt",
    posterSrc: "/dronescout-bridge-setup-poster.jpg",
  },
  {
    duration: "8 min • Teams configuration",
    title: "Configure team drones and organization access",
    copy: "Create a CalTopo tracking Access URL and Connect Key, add your organization’s drones and API tuple, verify Shared Locations and a team map, set Drone Ownership, and protect ORG access with the device screen lock. This is a one-time setup; organizations with an r2c-tracker account can optionally distribute the configuration from System Admin.",
    videoSrc: "/configure-team-drones-caltopo-teams.mp4?rev=20261130a-nomap",
    captionsSrc: "/configure-team-drones-caltopo-teams.vtt",
    posterSrc: "/configure-team-drones-caltopo-teams-poster.jpg",
  },
  {
    duration: "8 min • Field video",
    title: "Stream drone video to RID2Caltopo",
    copy: "Give a squinter a live view to review in real time, pair video with the drone’s position, confirm recording, mark the drone Mine or Not Mine, and capture clues to coordinate with Incident Command.",
    videoSrc: "/stream-drone-video-to-rid2caltopo.mp4?rev=20261202a-controller-notes",
    captionsSrc: "/stream-drone-video-to-rid2caltopo.vtt",
    posterSrc: "/stream-drone-video-to-rid2caltopo-poster.jpg",
  },
  {
    duration: "Offline maps",
    title: "Download and share maps before the mission",
    copy: "Download USGS and USFS basemaps for offline use, then share available cached maps, terrain, and mapping layers in a map package. Sharing the USGS and USFS basemaps themselves is available in the current release (2.6.1).",
    videoSrc: "/download-share-offline-maps.mp4?rev=20261129b-paced",
    captionsSrc: "/download-share-offline-maps.vtt",
    posterSrc: "/download-share-offline-maps-poster.jpg",
  },
  {
    duration: "8 min • Site administration",
    title: "Administer an organization site",
    copy: "Activate a new site administrator, publish the organization configuration, set privacy and retention, review service status, delegate member roles, enroll field devices, and manage flight records.",
    videoSrc: "/organization-site-administration.mp4?rev=20261129b-paced-context",
    captionsSrc: "/organization-site-administration.vtt",
    posterSrc: "/organization-site-administration-poster.jpg",
  },
];

function BrandMark() {
  return (
    <img
      className="brand-mark"
      src="/icon-64.png"
      width={28}
      height={28}
      alt=""
      aria-hidden="true"
    />
  );
}

function ArrowIcon() {
  return <span aria-hidden="true">↗</span>;
}

export default function Home() {
  return (
    <main id="main" tabIndex={-1} className="site-shell">
      <section className="hero" id="top">
        <div className="hero-copy">
          <h1>
            Track <em>drone assignments and search coverage</em> in real time.
          </h1>
          <p className="hero-lede">
            RID2Caltopo turns broadcast Remote ID into shared field awareness—
            helping search teams see drones, preserve coverage, and coordinate
            operations from Android, iPhone, and iPad.
          </p>
          <p className="availability-note">
            <a
              className="store-badge"
              href={playStoreUrl}
              target="_blank"
              rel="noreferrer"
            >
              <GooglePlayIcon />
              <span className="store-badge-text">
                <span className="sr-only">Download RID2Caltopo on </span>
                <small>Android</small>
                Google Play
              </span>
            </a>
            <a
              className="store-badge"
              href={appStoreUrl}
              target="_blank"
              rel="noreferrer"
            >
              <AppleIcon />
              <span className="store-badge-text">
                <span className="sr-only">Download RID2Caltopo on the </span>
                <small>iPhone &amp; iPad</small>
                App Store
              </span>
            </a>
          </p>
        </div>

        <HeroShot />
      </section>

      <section className="trust-strip" aria-label="Project principles">
        <span>Purpose-built for volunteer search teams</span>
        <span>Android • iPhone • iPad</span>
        <span>Open-source core</span>
      </section>

      <section className="how-it-works section" aria-labelledby="how-title">
        <div className="section-heading">
          <p className="eyebrow">The field link</p>
          <h2 id="how-title">From drone signal to a useful search record.</h2>
        </div>
        <div className="signal-flow">
          <article>
            <div className="flow-icon drone-icon" aria-hidden="true">✣</div>
            <p className="step">STEP 01</p>
            <h3>Drone broadcasts</h3>
            <p>
              Drones used in SAR should advertise Remote ID.
            </p>
          </article>
          <div className="flow-line" aria-hidden="true"><span>RADIO</span></div>
          <article className="bridge-card">
            <img
              src="/dronescout-ds100-anker-field.jpg"
              srcSet="/dronescout-ds100-anker-field-480.jpg 480w, /dronescout-ds100-anker-field-800.jpg 800w, /dronescout-ds100-anker-field.jpg 1400w"
              sizes="(max-width: 560px) 100vw, (max-width: 1100px) 50vw, 400px"
              width={1400}
              height={919}
              loading="lazy"
              decoding="async"
              alt="BlueMark DroneScout DS100 Remote ID bridge connected to an Anker USB power bank"
            />
            <div>
              <p className="step">STEP 02</p>
              <h3>Bridge receives</h3>
              <p>
                A DroneScout Bridge can receive Remote ID broadcasts over
                thousands of feet when terrain, line of sight, and radio
                conditions cooperate.
              </p>
              <ReceiverOptions />
            </div>
          </article>
          <div className="flow-line" aria-hidden="true"><span>BRIDGE LINK</span></div>
          <article>
            <div className="flow-icon device-icon" aria-hidden="true">⌖</div>
            <p className="step">STEP 03</p>
            <h3>RID2Caltopo records</h3>
            <p>
              RID2Caltopo records tracks locally and can write tracks to{" "}
              <CalTopoLink /> incident maps in real time.
            </p>
          </article>
          <div className="flow-line" aria-hidden="true"><span>LOCAL VIDEO</span></div>
          <article>
            <div className="flow-icon map-icon" aria-hidden="true">▶</div>
            <p className="step">STEP 04</p>
            <h3>Squinters review video</h3>
            <p>
              Stream video locally from a drone to a tablet so squinters can
              review the drone&rsquo;s video stream in real time. Squinters
              coordinate clue placement and reporting with Incident Command
              (IC).
            </p>
          </article>
        </div>
      </section>

      <section className="capabilities section" id="capabilities">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">A clear capability boundary</p>
            <h2>Free app first. Tracker when coordination grows.</h2>
          </div>
          <p>
            RID2Caltopo and a DroneScout Bridge provide the core field tools. An
            optional <a className="inline-link" href="/tracker">r2c-tracker service</a>{" "}
            adds cross-device coordination and server-side services.
          </p>
        </div>
        <div className="capability-split">
          <article className="capability-panel free-panel">
            <div className="capability-panel-heading">
              <div>
                <span className="cap-kicker">FREE RID2CALTOPO APP</span>
                <h3>Lots of capabilities included.</h3>
              </div>
              <span className="cap-price">$0</span>
            </div>
            <p className="cap-summary">
              Install the app, deploy a DroneScout Bridge for reliable
              Remote ID reception, and connect directly to your{" "}
              <CalTopoLink /> map.
            </p>
            <ul className="capability-list">
              {freeCapabilities.map((capability) => (
                <li key={capability}>
                  <span className="capability-check" aria-hidden="true">✓</span>
                  <span className="capability-copy">
                    <CalTopoText text={capability} />
                  </span>
                </li>
              ))}
              <li>
                <span aria-hidden="true">✓</span>
                Use the core field tools without an online coordination service
              </li>
            </ul>
          </article>
          <article className="capability-panel tracker-panel">
            <div className="capability-panel-heading">
              <div>
                <span className="cap-kicker">OPTIONAL MANAGED TIER</span>
                <h3>Adds compliance awareness and coordination.</h3>
              </div>
              <span className="cap-adds">STARTER</span>
            </div>
            <p className="cap-summary">
              Each organization receives a platform-funded usage allowance
              during the managed pilot. An expanding list of features
              includes:
            </p>
            <ol className="managed-feature-list">
              {managedCapabilities.map((capability) => (
                <li key={capability.number}>
                  <span>{capability.number}</span>
                  <div>
                    <strong>{capability.title}</strong>
                    <p><CalTopoText text={capability.copy} /></p>
                  </div>
                </li>
              ))}
            </ol>
            <p className="compliance-note">
              Record retention supports an organization&apos;s documentation;
              operators remain responsible for their authorization, procedures,
              and applicable FAA requirements.{" "}
              <a href="https://www.faa.gov/newsroom/beyond-visual-line-sight-bvlos">
                FAA BVLOS information
              </a>
            </p>
          </article>
        </div>
      </section>

      <section className="choice-section section" id="get-started">
        <div className="section-heading centered">
          <p className="eyebrow">Choose your path</p>
          <h2>The app stays free. Coordination is your choice.</h2>
          <p>
            The app and Bridge can work directly with <CalTopoLink />. Teams that need
            distributed coordination can learn about the{" "}
            <a className="inline-link" href="/tracker">r2c-tracker service</a>,
            host it themselves, or join the managed pilot.
          </p>
        </div>
        <div className="choice-grid" id="plans">
          <article>
            <div className="choice-top">
              <span className="choice-label">COMMUNITY</span>
              <span className="price">$0 <small>forever</small></span>
            </div>
            <h3>Run it your way.</h3>
            <p>
              Use the mobile app locally, publish directly to <CalTopoLink />, or deploy
              and administer your own open-source tracker.
            </p>
            <ul>
              <li>Free Android and Apple apps</li>
              <li>Local Remote ID awareness</li>
              <li>Optional <CalTopoLink /> publishing</li>
              <li>Open r2c-tracker source</li>
            </ul>
            <a
              className="button button-card"
              href="https://github.com/UAS4SAR/r2c-tracker"
            >
              Self-host the tracker <ArrowIcon />
            </a>
          </article>

          <article className="managed-plan">
            <div className="choice-top">
              <span className="choice-label">MANAGED PILOT</span>
              <span className="price">Usage allowance included <small>platform-funded during the pilot</small></span>
            </div>
            <h3>Let us handle the tracker.</h3>
            <p>
              A managed pilot for volunteer organizations that want
              compliance awareness and incident-wide coordination without
              administering cloud infrastructure.
            </p>
            <ul>
              <li>FAA, airspace, and protected-land checks</li>
              <li>Multiple R2C zones and Bridges per incident</li>
              <li>Organization-wide flight record support</li>
              <li>Pilot-authorized live video to Incident Command</li>
              <li>Organization onboarding</li>
              <li>Reasonable-use cloud hosting</li>
            </ul>
            <a className="button button-card" href="/managed-pilot">
              Request a managed pilot <ArrowIcon />
            </a>
            <p className="fine-print">
              The managed pilot has no fixed end date, and R2C Tracker does not
              currently accept payments. Site administrators can
              monitor their team&apos;s attributed usage and decide who may request
              streams and when, based on the organization&apos;s priorities.
            </p>
          </article>
        </div>
      </section>

      <section className="tutorials section" id="tutorials">
        <div className="section-heading split-heading">
          <div>
            <p className="eyebrow">Learn in the field</p>
            <h2>Short tutorials. Real workflows.</h2>
          </div>
          <p>
            Start by connecting your personal <CalTopoLink /> account, then set up the
            DroneScout Bridge and controller video. Organizations can also use
            Teams credentials and follow the Teams configuration video. Download and share USGS and
            USFS maps ahead of time for offline use. Managed organizations can
            also follow the site-administration guide.
          </p>
        </div>
        <div className="tutorial-grid">
          {tutorials.map((tutorial, index) => (
            <article key={tutorial.title}>
              {tutorial.videoSrc ? (
                <video
                  className="tutorial-video"
                  controls
                  playsInline
                  preload="none"
                  poster={tutorial.posterSrc ?? undefined}
                  aria-label={`${tutorial.title} video`}
                >
                  <source src={tutorial.videoSrc} type="video/mp4" />
                  {tutorial.captionsSrc && (
                    <track kind="captions" src={tutorial.captionsSrc} srcLang="en" label="English" default />
                  )}
                  Your browser does not support embedded video. You can download
                  the tutorial from the video controls instead.
                </video>
              ) : (
                <div className="video-placeholder">
                  <span className="play-button" aria-hidden="true">▶</span>
                  <span className="video-index">0{index + 1}</span>
                </div>
              )}
              <p className="step">{tutorial.duration}</p>
              <h3><CalTopoText text={tutorial.title} /></h3>
              <p><CalTopoText text={tutorial.copy} /></p>
              {tutorial.videoSrc.startsWith("/connect-personal-caltopo-account.mp4") && (
                <details className="tutorial-transcript">
                  <summary>Read the tutorial</summary>
                  <ol>
                    <li>Connect to the internet. In RID2Caltopo, open the main menu and choose Settings.</li>
                    <li>Under Personal Login Support, tap Sign in.</li>
                    <li>Read the sign-in prompt and tap Continue. Sign in to the <CalTopoLink /> account that has access to your maps, using your usual sign-in provider.</li>
                    <li>On the activation page, check the confirmation box and tap Sync Account. Wait for the app to return and load your account.</li>
                    <li>In RID2Caltopo, click the No map chip at the top of the display to open a map. To switch between Teams and Personal credentials, click the Credentials link. Browse to a map and select it. To publish tracks, choose a map where your account has update permission.</li>
                  </ol>
                  <p>To remove the personal credential from this device, choose Log out under Personal Login Support in Settings. It may still appear in your <CalTopoLink /> account until you remove it there. Organization Teams credentials remain separate.</p>
                </details>
              )}
              {tutorial.videoSrc.startsWith("/download-share-offline-maps.mp4") && (
                <details className="tutorial-transcript">
                  <summary>Read the tutorial</summary>
                  <ol>
                    <li>While connected to the internet, open the operational map and frame the area you need. Open the map settings gear and choose Download Map.</li>
                    <li>Choose Current Visible Map or an available boundary. Select USGS Scanned Topo or USFS Topo and the zoom levels you need. You can also select Contours, DEM elevation data, and AOL obstacle tiles.</li>
                    <li>Review the estimate and available storage. Reduce the area or detail, or adjust the map cache limit in Manage Storage if needed. Tap Start and wait for completion; retry any failures.</li>
                    <li>To share eligible cached data, frame the area on the map. Open map settings, then Map Management &gt; Export Map Package. Select the data and tap Prepare Map Package. Export uses the current visible region and does not download additional data.</li>
                    <li>By default, packages include available cached USGS and USFS basemaps, contours, DEM, AOL, and available R2C mapping layers. Review the selected contents before preparing the package. OSM and Esri basemaps and credentials are not included.</li>
                    <li>On Android, connect both devices to the same Wi-Fi or hotspot, keep the package QR panel open, and scan it from Import Config on the receiving device. On Apple, use Share Map Package to send the ZIP; the receiver chooses the file in Import Config. Wait for the import to complete.</li>
                    <li>Before departure, select the downloaded map layer and verify the area and required detail offline. On each receiving device, confirm the imported map and terrain data are present.</li>
                  </ol>
                </details>
              )}
              {tutorial.captionsSrc && tutorialTranscripts[tutorial.captionsSrc] && (
                <details className="tutorial-transcript">
                  <summary>Read the tutorial</summary>
                  {tutorialTranscripts[tutorial.captionsSrc].map((paragraph) => (
                    <p key={paragraph}><CalTopoText text={paragraph} /></p>
                  ))}
                  {tutorial.videoSrc?.startsWith("/stream-drone-video-to-rid2caltopo.mp4") && (
                    <p>
                      Example USB-C microphone dongle for lower-end DJI controllers (an example only, not an endorsement):{" "}
                      <a className="transcript-link" href="https://a.co/d/0i6BR9Sq" target="_blank" rel="noopener">
                        USB-C mini microphone on Amazon
                      </a>
                    </p>
                  )}
                </details>
              )}
              {tutorial.videoSrc ? (
                <a className="watch-now" href={tutorial.videoSrc}>
                  Watch or download video <ArrowIcon />
                </a>
              ) : (
                <span className="coming-soon">Video coming soon</span>
              )}
            </article>
          ))}
        </div>
      </section>

      <section className="download-cta section" id="download">
        <div>
          <h2>Download the app</h2>
          <p>Choose your platform to get RID2Caltopo.</p>
        </div>
        <div className="download-actions">
          <article className="store-option">
            <div>
              <p className="store-platform">Android • Google Play</p>
              <a
                className="button button-light"
                href={playStoreUrl}
                target="_blank"
                rel="noreferrer"
              >
                Get RID2Caltopo on Google Play <ArrowIcon />
              </a>
              <p className="store-note">
                Current release for Android phones and tablets.
              </p>
            </div>
            <img
              className="store-qr"
              src="/qr-google-play.svg"
              width="132"
              height="132"
              loading="lazy"
              alt="QR code that opens RID2Caltopo on Google Play"
            />
          </article>
          <article className="store-option">
            <div>
              <p className="store-platform">iPhone &amp; iPad • App Store</p>
              <a
                className="button button-light"
                href={appStoreUrl}
                target="_blank"
                rel="noreferrer"
              >
                Download on the App Store <ArrowIcon />
              </a>
              <p className="store-note">
                Requires iOS or iPadOS 17 or later.
              </p>
            </div>
            <img
              className="store-qr"
              src="/qr-app-store.svg"
              width="132"
              height="132"
              loading="lazy"
              alt="QR code that opens RID2Caltopo on the App Store"
            />
          </article>
          <span>
            Questions?{" "}
            <Link href="/contact">Contact us</Link> or email {contactEmail}.
          </span>
        </div>
      </section>

      <section className="roadmap section">
        <div className="section-heading">
          <p className="eyebrow">Looking ahead</p>
          <h2>Build what field teams actually need next.</h2>
        </div>
        <div className="roadmap-row">
          <span>FREE APP</span>
          <strong>Remote ID • Shared tracks • Local video • Anomaly assist</strong>
        </div>
        <div className="roadmap-row">
          <span>MANAGED STARTER</span>
          <strong>FAA / airspace / land checks • Multi-zone incidents • BVLOS records • Pilot-authorized IC video</strong>
        </div>
        <div className="roadmap-row future">
          <span>EXPLORING</span>
          <strong>Cloud video storage and playback • Trained-model video review</strong>
        </div>
        <p className="roadmap-disclaimer">
          Roadmap items are research directions, not release commitments.
          Operational decisions must always be based on verified information,
          trained personnel, and applicable procedures.
        </p>
      </section>

      <footer>
        <div className="footer-brand">
          <a className="brand" href="#top">
            <BrandMark />
            <span>RID<span className="brand-two">2</span>CalTopo</span>
          </a>
          <p>Open tools for better search awareness.</p>
        </div>
        <div className="footer-links">
          <div>
            <strong>PROJECT</strong>
            <a href="https://github.com/UAS4SAR/RID2Caltopo">App source code</a>
            <a href="https://github.com/UAS4SAR/r2c-tracker">Tracker source code</a>
            <Link href="/tips">Tips &amp; tricks</Link>
          </div>
          <div>
            <strong>CONNECT</strong>
            <a href="https://rid2caltopo.discourse.group/">Community forum</a>
            <EmailContact email={contactEmail} />
            <Link href="/managed-pilot">Managed pilot</Link>
            <a href="#download">Download the app</a>
          </div>
        </div>
        <div className="footer-bottom">
          <span>
            © {new Date().getFullYear()} UAS4SAR LLC. RID2Caltopo is developed
            and operated by UAS4SAR LLC.
          </span>
          <span>
            RID2Caltopo is an operational aid—not a sole source for aviation,
            navigation, or safety decisions.
          </span>
        </div>
      </footer>
    </main>
  );
}
