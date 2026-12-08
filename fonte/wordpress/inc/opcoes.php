<?php
/**
 * Dados do escritório e textos editáveis em Aparência > Personalizar.
 *
 * Os valores padrão vêm de inc/padroes.json, gerado a partir do projeto. O que
 * for salvo no painel passa a valer no lugar deles.
 *
 * @package FernandesSa
 */

defined( 'ABSPATH' ) || exit;

/**
 * Lê um arquivo JSON da pasta inc/ do tema (com cache por requisição).
 *
 * @param string $nome Nome do arquivo sem extensão.
 * @return array
 */
function fs_json( $nome ) {
	static $cache = array();
	if ( ! isset( $cache[ $nome ] ) ) {
		$arquivo        = get_template_directory() . '/inc/' . $nome . '.json';
		$cache[ $nome ] = file_exists( $arquivo ) ? (array) json_decode( (string) file_get_contents( $arquivo ), true ) : array();
	}
	return $cache[ $nome ];
}

/**
 * Valor de uma opção do escritório (telefone, e-mail, endereço, horário...).
 *
 * @param string $chave Chave da opção.
 * @return string
 */
function fs_opcao( $chave ) {
	$padroes = fs_json( 'padroes' );
	$padrao  = $padroes['opcoes'][ $chave ]['padrao'] ?? '';
	return (string) get_theme_mod( 'fs_' . $chave, $padrao );
}

/**
 * Imprime uma opção já escapada para HTML.
 *
 * @param string $chave Chave da opção.
 */
function fs_e( $chave ) {
	echo esc_html( fs_opcao( $chave ) );
}

/**
 * Imprime um texto editável. Textos com várias linhas viram itens de lista.
 *
 * @param string $chave Chave do texto.
 */
function fs_texto( $chave ) {
	$padroes = fs_json( 'padroes' );
	$padrao  = $padroes['textos'][ $chave ]['padrao'] ?? '';
	$texto   = (string) get_theme_mod( 'fs_t_' . $chave, $padrao );

	if ( false === strpos( $padrao, "\n" ) ) {
		echo esc_html( $texto );
		return;
	}
	foreach ( preg_split( '/\R/', $texto ) as $linha ) {
		if ( '' !== trim( $linha ) ) {
			echo '<li>' . esc_html( trim( $linha ) ) . '</li>';
		}
	}
}

/**
 * Link do WhatsApp com mensagem pronta.
 *
 * @param string $mensagem Mensagem inicial; vazia usa a padrão do painel.
 * @return string
 */
function fs_whatsapp_url( $mensagem = '' ) {
	$numero   = preg_replace( '/\D/', '', fs_opcao( 'whatsapp' ) );
	$mensagem = $mensagem ? $mensagem : fs_opcao( 'whatsapp_mensagem' );
	return 'https://wa.me/' . $numero . '?text=' . rawurlencode( $mensagem );
}

/**
 * Endereço do perfil no Instagram.
 *
 * @return string
 */
function fs_instagram_url() {
	return 'https://www.instagram.com/' . ltrim( fs_opcao( 'instagram_usuario' ), '@' ) . '/';
}

/**
 * Rua e número.
 *
 * @return string
 */
function fs_endereco_linha1() {
	return fs_opcao( 'rua' );
}

/**
 * Bairro, cidade, UF e CEP.
 *
 * @return string
 */
function fs_endereco_linha2() {
	return sprintf( '%s, %s – %s, CEP %s', fs_opcao( 'bairro' ), fs_opcao( 'cidade' ), fs_opcao( 'uf' ), fs_opcao( 'cep' ) );
}

/**
 * Endereço em uma linha, usado no mapa e nas rotas.
 *
 * @return string
 */
function fs_endereco_completo() {
	return sprintf( '%s, %s, %s - %s, %s', fs_opcao( 'rua' ), fs_opcao( 'bairro' ), fs_opcao( 'cidade' ), fs_opcao( 'uf' ), fs_opcao( 'cep' ) );
}

/**
 * Rota no Google Maps.
 *
 * @return string
 */
function fs_rota_google_maps() {
	return 'https://www.google.com/maps/dir/?api=1&destination=' . rawurlencode( fs_endereco_completo() );
}

/**
 * Rota no Waze.
 *
 * @return string
 */
function fs_rota_waze() {
	return 'https://waze.com/ul?q=' . rawurlencode( fs_endereco_completo() ) . '&navigate=yes';
}

/**
 * Mapa incorporado do Google.
 *
 * @return string
 */
function fs_mapa_incorporado() {
	return 'https://maps.google.com/maps?q=' . rawurlencode( fs_endereco_completo() ) . '&z=16&output=embed';
}

/**
 * Hora cheia de abertura ou fechamento (8, 18...).
 *
 * @param string $qual 'abre' ou 'fecha'.
 * @return int
 */
function fs_hora( $qual ) {
	return (int) fs_opcao( $qual );
}

/**
 * Sociedades de advocacia preenchidas no painel.
 *
 * @return array[]
 */
function fs_sociedades() {
	$padroes    = fs_json( 'padroes' );
	$sociedades = array();
	foreach ( $padroes['sociedades'] as $indice => $padrao ) {
		$sociedade = array();
		foreach ( $padrao as $campo => $valor ) {
			$sociedade[ $campo ] = (string) get_theme_mod( "fs_sociedade{$indice}_{$campo}", $valor );
		}
		if ( '' !== trim( $sociedade['nome'] ) ) {
			$sociedades[] = $sociedade;
		}
	}
	return $sociedades;
}

/**
 * Linhas de identificação das sociedades no rodapé.
 */
function fs_sociedades_rodape() {
	$sociedades = fs_sociedades();
	if ( ! $sociedades ) {
		return;
	}
	echo '<p class="footer-sociedades">';
	foreach ( $sociedades as $sociedade ) {
		printf(
			'<span>%s · <span class="nowrap">CNPJ %s</span></span>',
			esc_html( $sociedade['nome'] ),
			esc_html( $sociedade['cnpj'] )
		);
	}
	echo '</p>';
}

/**
 * Lista das sociedades na política de privacidade ([fs_sociedades]).
 *
 * @return string
 */
function fs_sociedades_lista() {
	$sociedades = fs_sociedades();
	$itens      = array();
	foreach ( $sociedades as $sociedade ) {
		$itens[] = sprintf(
			'<strong>%s</strong>, CNPJ %s, sob responsabilidade do %s (%s)',
			esc_html( $sociedade['razao_social'] ),
			esc_html( $sociedade['cnpj'] ),
			esc_html( $sociedade['advogado'] ),
			esc_html( $sociedade['oab'] )
		);
	}
	if ( ! $itens ) {
		return '';
	}
	return '<ul><li>' . implode( ';</li><li>', $itens ) . '.</li></ul>';
}
add_shortcode( 'fs_sociedades', 'fs_sociedades_lista' );

/**
 * Atalhos para usar os dados do escritório dentro do texto das páginas:
 * [fs_dado campo="email"], [fs_dado campo="whatsapp_exibicao"], [fs_dado campo="endereco"].
 *
 * @param array $atributos Atributos do atalho.
 * @return string
 */
function fs_atalho_dado( $atributos ) {
	$campo = sanitize_key( $atributos['campo'] ?? '' );
	if ( 'endereco' === $campo ) {
		return esc_html( fs_endereco_linha1() . ', ' . fs_endereco_linha2() );
	}
	return esc_html( fs_opcao( $campo ) );
}
add_shortcode( 'fs_dado', 'fs_atalho_dado' );

/**
 * Fotos (ou vídeo) que se alternam no banner da página inicial.
 *
 * @return array[] Itens com 'tipo' (imagem|video) e 'url'.
 */
function fs_slides_do_banner() {
	$padroes = fs_json( 'padroes' );
	$slides  = array();
	foreach ( $padroes['banner'] as $indice => $foto ) {
		$url = (string) get_theme_mod( "fs_banner{$indice}", '' );
		if ( 'remover' === $url ) {
			continue;
		}
		$slides[] = array(
			'tipo' => 'imagem',
			'url'  => $url ? $url : get_template_directory_uri() . '/assets/img/' . $foto,
		);
	}
	$video = (string) get_theme_mod( 'fs_banner_video', '' );
	if ( $video ) {
		$slides[] = array(
			'tipo' => 'video',
			'url'  => $video,
		);
	}
	return $slides;
}

/**
 * Campos de Aparência > Personalizar.
 *
 * @param WP_Customize_Manager $personalizar Gerenciador do Personalizar.
 */
function fs_registrar_personalizar( $personalizar ) {
	$padroes = fs_json( 'padroes' );

	$personalizar->add_panel(
		'fs_painel',
		array(
			'title'       => 'Fernandes & Sá',
			'description' => 'Dados do escritório e textos do site. As mudanças aparecem na prévia ao lado antes de publicar.',
			'priority'    => 1,
		)
	);

	$secoes = array(
		'contato'    => 'Contato e horário',
		'sociedades' => 'Sociedades (rodapé e privacidade)',
		'banner'     => 'Banner da página inicial',
	) + $padroes['secoes'];
	$ordem  = 10;
	foreach ( $secoes as $chave => $titulo ) {
		$personalizar->add_section(
			'fs_' . $chave,
			array(
				'title'    => $titulo,
				'panel'    => 'fs_painel',
				'priority' => $ordem,
			)
		);
		$ordem += 10;
	}

	foreach ( $padroes['opcoes'] as $chave => $opcao ) {
		$personalizar->add_setting(
			'fs_' . $chave,
			array(
				'default'           => $opcao['padrao'],
				'sanitize_callback' => 'email' === $opcao['tipo'] ? 'sanitize_email' : 'sanitize_text_field',
			)
		);
		$personalizar->add_control(
			'fs_' . $chave,
			array(
				'label'       => $opcao['rotulo'],
				'description' => $opcao['ajuda'] ?? '',
				'section'     => 'fs_contato',
				'type'        => $opcao['tipo'],
			)
		);
	}

	$rotulos = array(
		'razao_social' => 'Razão social',
		'nome'         => 'Nome no rodapé',
		'cnpj'         => 'CNPJ',
		'advogado'     => 'Advogado responsável',
		'oab'          => 'OAB',
	);
	foreach ( $padroes['sociedades'] as $indice => $sociedade ) {
		foreach ( $sociedade as $campo => $valor ) {
			$id = "fs_sociedade{$indice}_{$campo}";
			$personalizar->add_setting(
				$id,
				array(
					'default'           => $valor,
					'sanitize_callback' => 'sanitize_text_field',
				)
			);
			$personalizar->add_control(
				$id,
				array(
					'label'       => sprintf( 'Sociedade %d: %s', $indice + 1, $rotulos[ $campo ] ?? $campo ),
					'description' => 'nome' === $campo ? 'Deixe em branco para não exibir esta sociedade.' : '',
					'section'     => 'fs_sociedades',
				)
			);
		}
	}

	foreach ( $padroes['banner'] as $indice => $foto ) {
		$personalizar->add_setting(
			"fs_banner{$indice}",
			array(
				'default'           => '',
				'sanitize_callback' => 'esc_url_raw',
			)
		);
		$personalizar->add_control(
			new WP_Customize_Image_Control(
				$personalizar,
				"fs_banner{$indice}",
				array(
					'label'       => sprintf( 'Foto %d', $indice + 1 ),
					'description' => 'Sem foto escolhida, vale a do tema. Tamanho ideal: 1920 × 1080.',
					'section'     => 'fs_banner',
				)
			)
		);
	}
	$personalizar->add_setting(
		'fs_banner_video',
		array(
			'default'           => '',
			'sanitize_callback' => 'absint',
		)
	);
	$personalizar->add_control(
		new WP_Customize_Media_Control(
			$personalizar,
			'fs_banner_video',
			array(
				'label'       => 'Vídeo institucional (opcional)',
				'description' => 'MP4 curto e sem som. Entra depois das fotos.',
				'section'     => 'fs_banner',
				'mime_type'   => 'video',
			)
		)
	);

	foreach ( $padroes['textos'] as $chave => $texto ) {
		$multilinha = false !== strpos( $texto['padrao'], "\n" );
		$personalizar->add_setting(
			'fs_t_' . $chave,
			array(
				'default'           => $texto['padrao'],
				'sanitize_callback' => $multilinha ? 'sanitize_textarea_field' : 'sanitize_text_field',
			)
		);
		$personalizar->add_control(
			'fs_t_' . $chave,
			array(
				'label'   => $texto['rotulo'],
				'section' => 'fs_' . $texto['secao'],
				'type'    => $multilinha || strlen( $texto['padrao'] ) > 70 ? 'textarea' : 'text',
			)
		);
	}
}
add_action( 'customize_register', 'fs_registrar_personalizar' );

/**
 * O controle de vídeo guarda o ID do anexo; o site precisa do endereço.
 *
 * @param mixed $valor Valor salvo.
 * @return string
 */
function fs_video_do_banner( $valor ) {
	return $valor ? (string) wp_get_attachment_url( (int) $valor ) : '';
}
add_filter( 'theme_mod_fs_banner_video', 'fs_video_do_banner' );
