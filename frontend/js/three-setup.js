/**
 * Three.js Scene Setup
 * Creates 3D background with animated objects and camera controls
 */

class ThreeScene {
    constructor() {
        this.scene = null;
        this.camera = null;
        this.renderer = null;
        this.objects = [];
        this.particleSystem = null;
        this.raycaster = new THREE.Raycaster();
        this.mouse = new THREE.Vector2();
        this.mouseTarget = new THREE.Vector2();
        this.cameraTarget = new THREE.Vector3(0, 0, 100);
        this.init();
    }

    init() {
        try {
            // Get canvas element
            const canvas = document.getElementById('scene-canvas');
            if (!canvas) return;

            // Scene
            this.scene = new THREE.Scene();
            this.scene.background = null;
            this.scene.fog = new THREE.Fog(0x0a0e27, 1000, 3000);

            // Camera
            this.camera = new THREE.PerspectiveCamera(
                75,
                window.innerWidth / window.innerHeight,
                0.1,
                2000
            );
            this.camera.position.set(0, 0, 100);

            // Renderer
            this.renderer = new THREE.WebGLRenderer({
                canvas: canvas,
                antialias: true,
                alpha: true,
                precision: 'highp'
            });
            this.renderer.setSize(window.innerWidth, window.innerHeight);
            this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
            this.renderer.setClearColor(0x000000, 0);
            this.renderer.outputColorSpace = THREE.SRGBColorSpace;

            // Lighting
            this.createLighting();

            // Objects
            this.createObjects();

            // Particles
            this.createParticles();

            // Event listeners
            window.addEventListener('resize', () => this.onWindowResize());
            window.addEventListener('mousemove', (e) => this.onMouseMove(e));
            window.addEventListener('mouseenter', () => this.onMouseEnter());
            window.addEventListener('mouseleave', () => this.onMouseLeave());

            // Start animation loop
            this.animate();
        } catch (error) {
            console.warn('Three.js initialization warning (3D may be disabled):', error);
        }
    }

    createLighting() {
        // Ambient light
        const ambientLight = new THREE.AmbientLight(0x0099ff, 0.4);
        this.scene.add(ambientLight);

        // Directional light 1 (Cyan)
        const dirLight1 = new THREE.DirectionalLight(0x00d4ff, 0.6);
        dirLight1.position.set(100, 100, 100);
        this.scene.add(dirLight1);

        // Directional light 2 (Magenta)
        const dirLight2 = new THREE.DirectionalLight(0xff006e, 0.4);
        dirLight2.position.set(-100, -100, 100);
        this.scene.add(dirLight2);

        // Point light (Purple)
        const pointLight = new THREE.PointLight(0x7c3aed, 0.5);
        pointLight.position.set(0, 0, 150);
        this.scene.add(pointLight);
    }

    createObjects() {
        // Floating cubes
        const geometries = [
            new THREE.BoxGeometry(10, 10, 10),
            new THREE.OctahedronGeometry(8),
            new THREE.TetrahedronGeometry(8),
            new THREE.IcosahedronGeometry(8),
            new THREE.DodecahedronGeometry(8)
        ];

        const materials = [
            new THREE.MeshStandardMaterial({
                color: 0x00d4ff,
                emissive: 0x00d4ff,
                emissiveIntensity: 0.3,
                wireframe: false,
                metalness: 0.8,
                roughness: 0.2
            }),
            new THREE.MeshStandardMaterial({
                color: 0xff006e,
                emissive: 0xff006e,
                emissiveIntensity: 0.3,
                wireframe: false,
                metalness: 0.8,
                roughness: 0.2
            }),
            new THREE.MeshStandardMaterial({
                color: 0x7c3aed,
                emissive: 0x7c3aed,
                emissiveIntensity: 0.3,
                wireframe: false,
                metalness: 0.8,
                roughness: 0.2
            })
        ];

        // Create 5 floating objects
        for (let i = 0; i < 5; i++) {
            const geometry = geometries[i];
            const material = materials[i % materials.length];
            const mesh = new THREE.Mesh(geometry, material);

            // Position
            mesh.position.x = (Math.random() - 0.5) * 400;
            mesh.position.y = (Math.random() - 0.5) * 300;
            mesh.position.z = (Math.random() - 0.5) * 200;

            // Rotation
            mesh.rotation.x = Math.random() * Math.PI;
            mesh.rotation.y = Math.random() * Math.PI;
            mesh.rotation.z = Math.random() * Math.PI;

            // Store data
            mesh.userData.velocity = {
                x: (Math.random() - 0.5) * 0.5,
                y: (Math.random() - 0.5) * 0.5,
                z: (Math.random() - 0.5) * 0.5,
                rotX: (Math.random() - 0.5) * 0.01,
                rotY: (Math.random() - 0.5) * 0.01,
                rotZ: (Math.random() - 0.5) * 0.01
            };

            this.scene.add(mesh);
            this.objects.push(mesh);
        }
    }

    createParticles() {
        const particleCount = 200;
        const geometry = new THREE.BufferGeometry();
        const positions = new Float32Array(particleCount * 3);
        const velocities = [];

        for (let i = 0; i < particleCount * 3; i += 3) {
            positions[i] = (Math.random() - 0.5) * 500;
            positions[i + 1] = (Math.random() - 0.5) * 500;
            positions[i + 2] = (Math.random() - 0.5) * 500;

            velocities.push({
                x: (Math.random() - 0.5) * 0.2,
                y: (Math.random() - 0.5) * 0.2,
                z: (Math.random() - 0.5) * 0.2
            });
        }

        geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));

        const material = new THREE.PointsMaterial({
            color: 0x00d4ff,
            size: 1.5,
            sizeAttenuation: true,
            transparent: true,
            opacity: 0.6
        });

        this.particleSystem = new THREE.Points(geometry, material);
        this.particleSystem.userData.velocities = velocities;
        this.scene.add(this.particleSystem);
    }

    onMouseMove(event) {
        // Normalize mouse position to -1 to 1
        this.mouseTarget.x = (event.clientX / window.innerWidth) * 2 - 1;
        this.mouseTarget.y = -(event.clientY / window.innerHeight) * 2 + 1;
    }

    onMouseEnter() {
        // Could add hover effects here
    }

    onMouseLeave() {
        this.mouseTarget.set(0, 0);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        // Smooth mouse tracking
        this.mouse.lerp(this.mouseTarget, 0.05);

        // Update camera position
        const targetX = this.mouse.x * 50;
        const targetY = this.mouse.y * 30;
        this.cameraTarget.x = targetX;
        this.cameraTarget.y = targetY;
        this.camera.position.lerp(this.cameraTarget, 0.02);

        // Rotate camera to look slightly towards mouse
        const lookX = this.mouse.x * 10;
        const lookY = this.mouse.y * 10;
        const lookTarget = new THREE.Vector3(lookX, lookY, 0);
        this.camera.lookAt(lookTarget);

        // Update objects
        this.objects.forEach((obj) => {
            // Position
            obj.position.x += obj.userData.velocity.x;
            obj.position.y += obj.userData.velocity.y;
            obj.position.z += obj.userData.velocity.z;

            // Wrap around
            if (Math.abs(obj.position.x) > 250) obj.userData.velocity.x *= -1;
            if (Math.abs(obj.position.y) > 200) obj.userData.velocity.y *= -1;
            if (Math.abs(obj.position.z) > 200) obj.userData.velocity.z *= -1;

            // Rotation
            obj.rotation.x += obj.userData.velocity.rotX;
            obj.rotation.y += obj.userData.velocity.rotY;
            obj.rotation.z += obj.userData.velocity.rotZ;

            // Glow effect based on distance to mouse
            const distance = Math.hypot(
                obj.position.x - this.mouse.x * 100,
                obj.position.y - this.mouse.y * 100
            );
            obj.material.emissiveIntensity = Math.max(0.3, 0.8 / (1 + distance / 100));
        });

        // Update particles
        if (this.particleSystem) {
            const positions = this.particleSystem.geometry.attributes.position.array;
            const velocities = this.particleSystem.userData.velocities;

            for (let i = 0; i < positions.length; i += 3) {
                const vel = velocities[i / 3];

                positions[i] += vel.x;
                positions[i + 1] += vel.y;
                positions[i + 2] += vel.z;

                // Wrap around
                if (positions[i] > 250) {
                    positions[i] = -250;
                    vel.x *= -1;
                }
                if (positions[i + 1] > 250) {
                    positions[i + 1] = -250;
                    vel.y *= -1;
                }
                if (positions[i + 2] > 250) {
                    positions[i + 2] = -250;
                    vel.z *= -1;
                }
            }

            this.particleSystem.geometry.attributes.position.needsUpdate = true;
        }

        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        const width = window.innerWidth;
        const height = window.innerHeight;

        this.camera.aspect = width / height;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(width, height);
    }

    dispose() {
        this.scene.children.forEach(child => {
            if (child.geometry) child.geometry.dispose();
            if (child.material) {
                if (Array.isArray(child.material)) {
                    child.material.forEach(mat => mat.dispose());
                } else {
                    child.material.dispose();
                }
            }
        });
        this.renderer.dispose();
    }
}

// Initialize Three.js scene when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
        window.threeScene = new ThreeScene();
    });
} else {
    window.threeScene = new ThreeScene();
}
